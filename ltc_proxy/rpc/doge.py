"""Dogecoin RPC calls for auxiliary chain merged mining"""

import json


async def createauxblock(session, aux_url: str, payout_address: str):
    """
    Create an auxiliary block for Dogecoin merged mining.

    Args:
        session: aiohttp session
        aux_url: Dogecoin RPC URL
        payout_address: Dogecoin address for block rewards

    Returns:
        Auxiliary block data including hash and chain ID
    """
    data = {
        "jsonrpc": "2.0",
        "id": "0",
        "method": "createauxblock",
        "params": [payout_address],
    }
    async with session.post(aux_url, data=json.dumps(data)) as resp:
        return await resp.json()


async def submitauxblock(session, aux_url: str, aux_hash: str, auxpow_hex: str):
    """
    Submit solved auxiliary proof-of-work for Dogecoin.

    Args:
        session: aiohttp session
        aux_url: Dogecoin RPC URL
        aux_hash: Auxiliary block hash
        auxpow_hex: Hex-encoded auxiliary proof-of-work

    Returns:
        Submission result (true if accepted, false if rejected)
    """
    data = {
        "jsonrpc": "2.0",
        "id": "0",
        "method": "submitauxblock",
        "params": [aux_hash, auxpow_hex],
    }
    async with session.post(aux_url, data=json.dumps(data)) as resp:
        return await resp.json()
