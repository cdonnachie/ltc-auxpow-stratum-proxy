import asyncio
from .config import Settings
from .logging_setup import setup_logging
from .state.template import TemplateState
from .state.updater import state_updater_loop, update_once
from .stratum.server import start_server
from .zmq.listener import TripleZMQListener


def run_with_settings(settings: Settings):
    logger = setup_logging(settings.verbose)
    
    # Determine mining mode
    aux_chains = []
    if settings.aux_url and settings.aux_address:
        aux_chains.append("DOGE")
    if settings.mewc_url and settings.mewc_address:
        aux_chains.append("MEWC")
    
    if aux_chains:
        mode = f"LTC + {' + '.join(aux_chains)} AuxPoW"
    else:
        mode = "LTC only"
    
    logger.info("Mode: %s", mode)
    if settings.aux_url and settings.aux_address:
        logger.info("DOGE address: %s", settings.aux_address)
    if settings.mewc_url and settings.mewc_address:
        logger.info("MEWC address: %s", settings.mewc_address)

    # Log ZMQ configuration
    if settings.enable_zmq:
        endpoints = [f"LTC: {settings.ltc_zmq_endpoint}"]
        if settings.aux_url:
            endpoints.append(f"DOGE: {settings.doge_zmq_endpoint}")
        if settings.mewc_url:
            endpoints.append(f"MEWC: {settings.mewc_zmq_endpoint}")
        logger.info("ZMQ enabled - %s", ", ".join(endpoints))
    else:
        logger.info("ZMQ disabled - using polling only")

    state = TemplateState()

    async def main():
        from aiohttp import ClientSession

        # Initialize database if enabled
        if settings.enable_database:
            from .db.schema import init_database, cleanup_old_data

            logger.info("Initializing database...")
            await init_database()

            # Start periodic cleanup task (runs every 4 hours)
            async def periodic_cleanup():
                while True:
                    try:
                        await asyncio.sleep(4 * 3600)  # 4 hours
                        await cleanup_old_data()
                    except Exception as e:
                        logger.error("Periodic database cleanup failed: %s", e)

            asyncio.create_task(periodic_cleanup())

        # Start web dashboard if enabled
        dashboard_task = None
        if settings.enable_dashboard:
            import uvicorn
            from .web.api import app, set_state

            logger.info("Starting web dashboard on port %d", settings.dashboard_port)
            set_state(state)

            # Create uvicorn config
            config = uvicorn.Config(
                app, host="0.0.0.0", port=settings.dashboard_port, log_level="warning"
            )
            server = uvicorn.Server(config)
            dashboard_task = asyncio.create_task(server.serve())

        async with ClientSession() as http:
            # ZMQ callbacks
            async def on_ltc_block(block_hash: str):
                logger.info("ZMQ: New LTC block %s, updating template", block_hash)
                try:
                    await update_once(state, settings, http, force_update=True)
                except Exception as e:
                    logger.error("Failed to update template on LTC block: %s", e)

            async def on_doge_block(block_hash: str):
                logger.info("ZMQ: New DOGE block %s, refreshing aux job", block_hash)
                try:
                    from .consensus.auxpow import refresh_aux_job

                    await refresh_aux_job(
                        state,
                        http,
                        settings.aux_url,
                        settings.aux_address,
                        force_update=True,
                    )
                    # Update template with new aux job if successful
                    if state.aux_job:
                        await update_once(state, settings, http, force_update=False)
                except Exception as e:
                    logger.error("Failed to refresh aux job on DOGE block: %s", e)

            async def on_mewc_block(block_hash: str):
                logger.info("ZMQ: New MEWC block %s, refreshing aux job", block_hash)
                try:
                    from .consensus.auxpow import refresh_mewc_job

                    await refresh_mewc_job(
                        state,
                        http,
                        settings.mewc_url,
                        settings.mewc_address,
                        force_update=True,
                    )
                    # Update template with new mewc job if successful
                    if state.mewc_job:
                        await update_once(state, settings, http, force_update=False)
                except Exception as e:
                    logger.error("Failed to refresh MEWC aux job on MEWC block: %s", e)

            # Create tasks
            tasks = []

            # Always start the state updater (now with reduced frequency when ZMQ is active)
            tasks.append(asyncio.create_task(state_updater_loop(state, settings)))

            # Start stratum server
            tasks.append(asyncio.create_task(start_server(state, settings)))

            # Start ZMQ listener if enabled
            if settings.enable_zmq:
                zmq_listener = TripleZMQListener(
                    ltc_endpoint=settings.ltc_zmq_endpoint,
                    doge_endpoint=(
                        settings.doge_zmq_endpoint if settings.aux_url else None
                    ),
                    mewc_endpoint=(
                        settings.mewc_zmq_endpoint if settings.mewc_url else None
                    ),
                    on_ltc_block=on_ltc_block,
                    on_doge_block=on_doge_block if settings.aux_url else None,
                    on_mewc_block=on_mewc_block if settings.mewc_url else None,
                )
                tasks.append(asyncio.create_task(zmq_listener.start()))

            # Add dashboard task if enabled
            if dashboard_task:
                tasks.append(dashboard_task)

            # Wait for any task to complete or fail
            await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)

    asyncio.run(main())


def run_from_env():
    run_with_settings(Settings())
