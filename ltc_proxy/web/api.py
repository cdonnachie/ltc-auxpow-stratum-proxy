"""FastAPI web server for mining dashboard"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import time
import logging
import os
from ..stratum import vardiff as _vardiff_mod

logger = logging.getLogger("WebAPI")

app = FastAPI(title="LTC-DOGE-MEWC Solo Mining Dashboard")

# Mount static files directory to serve images and other static assets
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Store reference to state (will be set on startup)
state = None


def set_state(mining_state):
    """Set the global state reference"""
    global state
    state = mining_state


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Serve the main dashboard HTML"""
    html_path = Path(__file__).parent / "static" / "index.html"
    if html_path.exists():
        return html_path.read_text()
    return "<h1>Dashboard HTML not found</h1>"


@app.get("/api/miners")
async def get_active_miners():
    """Get currently connected miners with live stats"""
    if not state:
        return JSONResponse({"miners": [], "total_hashrate_mhs": 0, "miner_count": 0})

    # Block-only mode: if SHARE_DIFFICULTY_DIVISOR <= 1.0, disable hashrate estimation
    try:
        divisor_val = float(os.getenv("SHARE_DIFFICULTY_DIVISOR", "1000"))
    except ValueError:
        divisor_val = 1000.0
    if divisor_val <= 1.0:
        miners_disabled = []
        now_ts = time.time()
        for session in state.all_sessions:
            worker = getattr(session, "_worker_name", "Unknown")
            miner_software = getattr(session, "_miner_software", "Unknown")
            start_time = getattr(session, "_connection_time", now_ts)
            uptime_seconds = int(now_ts - start_time)
            miners_disabled.append(
                {
                    "worker": worker,
                    "software": miner_software,
                    "assigned_difficulty": getattr(session, "_share_difficulty", None),
                    "hashrate_display": "—",
                    "hashrate_value": 0,
                    "hashrate_unit": "H/s",
                    "hashrate_instant_hs": 0,
                    "hashrate_ema_hs": 0,
                    "shares_in_window": 0,
                    "rel_error_est": 1.0,
                    "uptime_seconds": uptime_seconds,
                    "connected_at": int(start_time),
                    "hashrate_disabled": True,
                }
            )
        return JSONResponse(
            {
                "miners": miners_disabled,
                "hashrate_disabled": True,
                "total_hashrate_mhs": 0.0,
                "total_hashrate_display": "—",
                "total_instant_hs": 0.0,
                "total_ema_hs": 0.0,
                "total_instant_display": "—",
                "total_ema_display": "—",
                "total_rel_error_est": 1.0,
                "total_shares_in_window": 0,
                "miner_count": len(miners_disabled),
            }
        )

    miners = []
    current_time = time.time()
    total_instant_hs = 0.0
    total_ema_hs = 0.0
    total_shares = 0
    intervals_map = {}
    if _vardiff_mod.vardiff_manager is not None:
        try:
            intervals_map = await _vardiff_mod.vardiff_manager.all_intervals()
        except Exception:
            intervals_map = {}

    for session in state.all_sessions:
        worker = getattr(session, "_worker_name", "Unknown")
        miner_software = getattr(session, "_miner_software", "Unknown")
        assigned_diff = getattr(session, "_share_difficulty", None)

        # Get hashrate from share-based tracker with appropriate units
        from ..stratum.session import hashrate_tracker

        hashrate_display = hashrate_tracker.get_hashrate_display(worker)
        hashrate_mhs = hashrate_tracker.get_hashrate_mhs(
            worker
        )  # Keep for backward compatibility

        # Calculate connection duration
        start_time = getattr(session, "_connection_time", current_time)
        uptime_seconds = int(current_time - start_time)

        inst_hs = float(hashrate_display.get("instant", 0.0))
        ema_hs = float(hashrate_display.get("ema", inst_hs))
        shares_win = int(hashrate_display.get("shares", 0))
        total_instant_hs += inst_hs
        total_ema_hs += ema_hs
        total_shares += shares_win

        iv = intervals_map.get(worker, {})
        miners.append(
            {
                "worker": worker,
                "software": miner_software,
                "assigned_difficulty": assigned_diff,
                "hashrate_mhs": round(hashrate_mhs, 2),  # Legacy field
                "hashrate_display": hashrate_display[
                    "display"
                ],  # New formatted display (EMA biased)
                "hashrate_value": round(hashrate_display["value"], 2),
                "hashrate_unit": hashrate_display["unit"],
                "uptime_seconds": uptime_seconds,
                "connected_at": int(start_time),
                "hashrate_instant_hs": round(inst_hs, 2),
                "hashrate_ema_hs": round(ema_hs, 2),
                "shares_in_window": shares_win,
                "rel_error_est": round(hashrate_display.get("rel_error", 1.0), 4),
                "share_avg_interval": iv.get("avg_interval"),
                "share_ema_interval": iv.get("ema_interval"),
                "share_blended_interval": iv.get("blended_interval"),
                "target_interval": (
                    getattr(_vardiff_mod.vardiff_manager, "target", None)
                    if _vardiff_mod.vardiff_manager
                    else None
                ),
            }
        )
    # Calculate total hashrate in H/s for accurate aggregation
    total_hashrate_hs = 0
    for session in state.all_sessions:
        worker = getattr(session, "_worker_name", "Unknown")
        hashrate_display = hashrate_tracker.get_hashrate_display(worker)

        # Convert all to H/s for summation
        if hashrate_display["unit"] == "MH/s":
            total_hashrate_hs += hashrate_display["value"] * 1_000_000
        elif hashrate_display["unit"] == "KH/s":
            total_hashrate_hs += hashrate_display["value"] * 1_000
        else:  # H/s
            total_hashrate_hs += hashrate_display["value"]

    # Format total with appropriate unit
    if total_hashrate_hs >= 1_000_000:
        total_display = f"{total_hashrate_hs / 1_000_000:.2f} MH/s"
        total_mhs = total_hashrate_hs / 1_000_000
    elif total_hashrate_hs >= 1_000:
        total_display = f"{total_hashrate_hs / 1_000:.2f} KH/s"
        total_mhs = total_hashrate_hs / 1_000_000
    else:
        total_display = f"{total_hashrate_hs:.2f} H/s"
        total_mhs = total_hashrate_hs / 1_000_000

    # Helper to format dynamic units from raw H/s
    def _fmt(hs: float) -> tuple[str, float]:
        if hs >= 1_000_000_000:
            return f"{hs / 1_000_000_000:.2f} GH/s", hs / 1_000_000
        if hs >= 1_000_000:
            return f"{hs / 1_000_000:.2f} MH/s", hs / 1_000_000
        if hs >= 1_000:
            return f"{hs / 1_000:.2f} KH/s", hs / 1_000_000
        return f"{hs:.2f} H/s", hs / 1_000_000

    total_instant_display, total_instant_mhs = _fmt(total_instant_hs)
    total_ema_display, total_ema_mhs = _fmt(total_ema_hs)
    # Combined relative error (approx) using total accepted shares
    total_rel_error = 1 / (total_shares**0.5) if total_shares > 0 else 1.0

    return JSONResponse(
        {
            "miners": miners,
            "total_hashrate_mhs": round(total_mhs, 2),  # Legacy field
            "total_hashrate_display": total_display,  # Backward-compatible (EMA-like)
            "total_instant_hs": round(total_instant_hs, 2),
            "total_ema_hs": round(total_ema_hs, 2),
            "total_instant_display": total_instant_display,
            "total_ema_display": total_ema_display,
            "total_rel_error_est": round(total_rel_error, 4),
            "total_shares_in_window": total_shares,
            "miner_count": len(miners),
            "vardiff_enabled": _vardiff_mod.vardiff_manager is not None,
        }
    )


@app.get("/api/blocks")
async def get_blocks(limit: int = 50):
    """Get recent blocks found"""
    from ..db.schema import get_recent_blocks

    blocks = await get_recent_blocks(limit)
    return JSONResponse({"blocks": blocks})


@app.get("/api/blocks/{chain}")
async def get_chain_blocks(chain: str, limit: int = 10):
    """Get recent blocks for a specific chain (LTC, DOGE or MEWC)"""
    from ..db.schema import get_blocks_by_chain

    blocks = await get_blocks_by_chain(chain.upper(), limit)
    return JSONResponse({"blocks": blocks, "chain": chain.upper()})


@app.get("/api/stats")
async def get_stats(hours: int = 24):
    """Get summary statistics"""
    from ..db.schema import get_stats_summary

    stats = await get_stats_summary(hours)

    # Add current difficulty and target info
    if state:
        # LTC difficulty already stored as diff1-scaled in state.advertised_diff
        stats["current_ltc_difficulty"] = state.advertised_diff or 0
        # DOGE difficulty: compute diff1 from target hex if aux job present
        if state.aux_job and getattr(state.aux_job, "target", None):
            try:
                from ..consensus.targets import target_to_diff1

                doge_target_int = int(state.aux_job.target, 16)
                stats["current_doge_difficulty"] = target_to_diff1(doge_target_int)
            except Exception as e:
                logger.error("Failed to compute DOGE difficulty: %s", e)
                stats["current_doge_difficulty"] = 0
        else:
            stats["current_doge_difficulty"] = 0
        # MEWC difficulty: compute diff1 from target hex if aux2 job present
        if state.aux2_job and getattr(state.aux2_job, "target", None):
            try:
                from ..consensus.targets import target_to_diff1

                mewc_target_int = int(state.aux2_job.target, 16)
                stats["current_mewc_difficulty"] = target_to_diff1(mewc_target_int)
            except Exception as e:
                logger.error("Failed to compute MEWC difficulty: %s", e)
                stats["current_mewc_difficulty"] = 0
        else:
            stats["current_mewc_difficulty"] = 0
        stats["current_height_ltc"] = state.height
        stats["current_height_doge"] = state.aux_job.height if state.aux_job else 0
        stats["current_height_mewc"] = state.aux2_job.height if state.aux2_job else 0

        # Calculate Time-To-Find (TTF) estimates
        # Formula: TTF = (network_difficulty * 2^32) / hashrate_in_hs
        # Get total EMA hashrate from all miners
        from ..stratum.session import hashrate_tracker

        total_ema_hs = 0.0
        for session in state.all_sessions:
            worker = getattr(session, "_worker_name", "Unknown")
            hashrate_display = hashrate_tracker.get_hashrate_display(worker)
            ema_hs = float(hashrate_display.get("ema", 0.0))
            total_ema_hs += ema_hs

        # Calculate TTF for all three chains (in seconds)
        stats["ttf_ltc_seconds"] = None
        stats["ttf_doge_seconds"] = None
        stats["ttf_mewc_seconds"] = None

        if total_ema_hs > 0:
            ltc_diff = stats.get("current_ltc_difficulty", 0)
            doge_diff = stats.get("current_doge_difficulty", 0)
            mewc_diff = stats.get("current_mewc_difficulty", 0)

            if ltc_diff > 0:
                # TTF = (difficulty * 2^32) / hashrate
                stats["ttf_ltc_seconds"] = (ltc_diff * (2**32)) / total_ema_hs

            if doge_diff > 0:
                stats["ttf_doge_seconds"] = (doge_diff * (2**32)) / total_ema_hs

            if mewc_diff > 0:
                stats["ttf_mewc_seconds"] = (mewc_diff * (2**32)) / total_ema_hs

    return JSONResponse(stats)


@app.get("/api/payouts")
async def get_payout_info():
    """Get payout address information"""
    import os

    payout_info = {
        "ltc_address": None,
        "doge_address": None,
        "mewc_address": None,
        "ltc_source": "not_set",
        "doge_source": "not_set",
        "mewc_source": "not_set",
    }

    # Get DOGE address from environment
    doge_wallet = os.getenv("DOGE_WALLET_ADDRESS", "")
    if doge_wallet:
        payout_info["doge_address"] = doge_wallet
        payout_info["doge_source"] = "env_config"

    # Get MEWC address from environment
    mewc_wallet = os.getenv("MEWC_WALLET_ADDRESS", "")
    if mewc_wallet:
        payout_info["mewc_address"] = mewc_wallet
        payout_info["mewc_source"] = "env_config"

    # Get LTC address from first connected miner (if available)
    if state and hasattr(state, "pub_h160") and state.pub_h160:
        try:
            # Reconstruct the address from the stored pub_h160
            if getattr(state, "is_witness_address", False):
                # Bech32 address
                from ..utils.enc import bech32_encode

                hrp = "tltc" if getattr(state, "testnet", False) else "ltc"
                ltc_address = bech32_encode(hrp, state.pub_h160)
            else:
                # Legacy address
                import base58

                version = 111 if getattr(state, "testnet", False) else 48
                ltc_address = base58.b58encode_check(
                    bytes([version]) + state.pub_h160
                ).decode()

            payout_info["ltc_address"] = ltc_address
            payout_info["ltc_source"] = "first_miner"
        except Exception as e:
            logger.debug("Failed to reconstruct LTC address: %s", e)
            # Fallback: show partial info
            payout_info["ltc_address"] = (
                f"Set by first miner (pub_h160: {state.pub_h160.hex()[:20]}...)"
            )
            payout_info["ltc_source"] = "first_miner"

    return JSONResponse(payout_info)


@app.get("/api/vardiff_state")
async def get_vardiff_state():
    """Inspect current VarDiff manager state (if enabled)."""
    manager = _vardiff_mod.vardiff_manager
    if manager is None:
        return JSONResponse({"enabled": False})
    try:
        return JSONResponse({"enabled": True, **manager.export_state()})
    except Exception as e:
        return JSONResponse({"enabled": True, "error": str(e)}, status_code=500)


@app.get("/favicon.ico")
async def favicon():
    """Serve a favicon (reuse kylacoin logo) to avoid 404 noise."""
    logo_path = static_dir / "kylacoin-logo.png"
    if logo_path.exists():
        return FileResponse(str(logo_path))
    # Fallback: 1x1 transparent GIF bytes
    from fastapi import Response

    transparent_gif = (
        b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00"
        b"\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00,\x00"
        b"\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
    )
    return Response(content=transparent_gif, media_type="image/gif")


@app.post("/api/flush_hashrate")
async def flush_hashrate():
    """Clear in-memory hashrate tracking (5m window + EMA) for a fresh start."""
    from ..stratum.session import hashrate_tracker

    cleared_workers = len(hashrate_tracker.worker_shares)
    hashrate_tracker.worker_shares.clear()
    hashrate_tracker.worker_ema.clear()
    return JSONResponse(
        {
            "status": "flushed",
            "cleared_workers": cleared_workers,
            "timestamp": int(time.time()),
        }
    )


@app.get("/api/shares")
async def get_share_stats(worker: str = None, minutes: int = 10):
    """Get recent share statistics for debugging hashrate calculation"""
    try:
        from ..db.schema import get_recent_share_stats

        stats = await get_recent_share_stats(worker=worker, minutes=minutes)

        # Calculate some summary info
        if stats:
            total_accepted = sum(s.get("shares_accepted", 0) for s in stats)
            total_rejected = sum(s.get("shares_rejected", 0) for s in stats)
            avg_difficulties = [
                s.get("avg_difficulty", 0) for s in stats if s.get("avg_difficulty")
            ]
            avg_difficulty = (
                sum(avg_difficulties) / len(avg_difficulties) if avg_difficulties else 0
            )

            summary = {
                "total_accepted": total_accepted,
                "total_rejected": total_rejected,
                "acceptance_rate": (
                    (total_accepted / (total_accepted + total_rejected) * 100)
                    if (total_accepted + total_rejected) > 0
                    else 100
                ),
                "average_difficulty": avg_difficulty,
                "time_span_minutes": minutes,
            }
        else:
            summary = {
                "total_accepted": 0,
                "total_rejected": 0,
                "acceptance_rate": 100,
                "average_difficulty": 0,
                "time_span_minutes": minutes,
            }

        return JSONResponse(
            {"stats": stats, "summary": summary, "worker_filter": worker}
        )

    except ImportError:
        return JSONResponse({"error": "Database not enabled"}, status_code=503)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/api/cleanup")
async def manual_cleanup():
    """Manually trigger database cleanup"""
    try:
        from ..db.schema import cleanup_old_data

        await cleanup_old_data()
        return JSONResponse(
            {"status": "cleanup completed", "timestamp": int(time.time())}
        )

    except ImportError:
        return JSONResponse({"error": "Database not enabled"}, status_code=503)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.get("/api/health")
async def health_check():
    """Simple health check endpoint"""
    return JSONResponse(
        {"status": "ok", "timestamp": int(time.time()), "database": "connected"}
    )


@app.get("/api/system/config")
async def get_system_config():
    """Get current system configuration and enabled features"""
    config_data = {
        "vardiff": {
            "enabled": _vardiff_mod.vardiff_manager is not None,
            "target_interval": float(os.getenv("VARDIFF_TARGET_INTERVAL", "15.0")),
            "min_difficulty": float(os.getenv("VARDIFF_MIN_DIFFICULTY", "0.00001")),
            "max_difficulty": float(os.getenv("VARDIFF_MAX_DIFFICULTY", "0.1")),
        },
        "zmq": {
            "enabled": os.getenv("ENABLE_ZMQ", "true").lower() == "true",
            "ltc_endpoint": os.getenv("LTC_ZMQ_ENDPOINT", "tcp://litecoin:28332"),
            "doge_endpoint": os.getenv("DOGE_ZMQ_ENDPOINT", "tcp://dogecoin:28333"),
            "mewc_endpoint": os.getenv("MEWC_ZMQ_ENDPOINT", "tcp://meowcoin:28334"),
        },
        "notifications": {
            "discord": bool(os.getenv("DISCORD_WEBHOOK_URL", "").strip()),
            "telegram": bool(
                os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
                and os.getenv("TELEGRAM_CHAT_ID", "").strip()
            ),
        },
        "database": {
            "enabled": os.getenv("ENABLE_DATABASE", "false").lower() == "true",
        },
        "stratum": {
            "port": int(os.getenv("STRATUM_PORT", "54321")),
            "share_divisor": float(os.getenv("SHARE_DIFFICULTY_DIVISOR", "1000")),
        },
    }
    return JSONResponse(config_data)


@app.get("/api/daemon-status")
async def get_daemon_status():
    """Get status information from all blockchain daemons"""
    import aiohttp
    import json

    # Build RPC URLs from settings
    if not state:
        return JSONResponse(
            {
                "ltc": {"error": True, "syncing": False},
                "doge": {"error": True, "syncing": False},
                "mewc": {"error": True, "syncing": False},
            }
        )

    from ..config import Settings

    settings = Settings()

    ltc_url = f"http://{settings.rpcuser}:{settings.rpcpass}@{settings.rpcip}:{settings.rpcport}"
    doge_url = f"http://{settings.aux_rpcuser}:{settings.aux_rpcpass}@{settings.aux_rpcip}:{settings.aux_rpcport}"
    mewc_url = f"http://{settings.mewc_rpcuser}:{settings.mewc_rpcpass}@{settings.mewc_rpcip}:{settings.mewc_rpcport}"

    async def get_daemon_info(url: str):
        """Query a single daemon for blockchain and network info"""
        try:
            async with aiohttp.ClientSession() as session:
                # Get blockchain info
                blockchain_payload = {
                    "jsonrpc": "2.0",
                    "id": "daemon-status",
                    "method": "getblockchaininfo",
                    "params": [],
                }

                async with session.post(
                    url,
                    data=json.dumps(blockchain_payload),
                    timeout=aiohttp.ClientTimeout(total=5),
                ) as resp:
                    if resp.status != 200:
                        return {"error": True, "syncing": False}
                    blockchain_data = await resp.json()

                    if "error" in blockchain_data and blockchain_data["error"]:
                        return {"error": True, "syncing": False}

                    result = blockchain_data.get("result", {})

                    # Get network info for connections and version
                    network_payload = {
                        "jsonrpc": "2.0",
                        "id": "daemon-status",
                        "method": "getnetworkinfo",
                        "params": [],
                    }

                    async with session.post(
                        url,
                        data=json.dumps(network_payload),
                        timeout=aiohttp.ClientTimeout(total=5),
                    ) as net_resp:
                        network_data = await net_resp.json()
                        net_result = network_data.get("result", {})

                        return {
                            "error": False,
                            "syncing": result.get("initialblockdownload", False)
                            or result.get("verificationprogress", 1.0) < 0.9999,
                            "blocks": result.get("blocks", 0),
                            "verification_progress": result.get(
                                "verificationprogress", 0.0
                            ),
                            "connections": net_result.get("connections", 0),
                            "version": net_result.get("subversion", "Unknown").strip(
                                "/"
                            ),
                        }
        except Exception as e:
            logger.warning(f"Failed to get daemon info from {url}: {e}")
            return {"error": True, "syncing": False}

    # Query all three daemons in parallel
    import asyncio

    ltc_info, doge_info, mewc_info = await asyncio.gather(
        get_daemon_info(ltc_url),
        get_daemon_info(doge_url),
        get_daemon_info(mewc_url),
        return_exceptions=True,
    )

    # Handle exceptions from gather
    if isinstance(ltc_info, Exception):
        ltc_info = {"error": True, "syncing": False}
    if isinstance(doge_info, Exception):
        doge_info = {"error": True, "syncing": False}
    if isinstance(mewc_info, Exception):
        mewc_info = {"error": True, "syncing": False}

    return JSONResponse({"ltc": ltc_info, "doge": doge_info, "mewc": mewc_info})
