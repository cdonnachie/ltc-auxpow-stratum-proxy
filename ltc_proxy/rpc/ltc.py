"""Litecoin RPC calls for parent chain mining"""

import json


async def getblocktemplate(session, node_url: str, include_mweb: bool = True):
    """
    Get block template from Litecoin node.

    Args:
        session: aiohttp session
        node_url: Litecoin RPC URL
        include_mweb: Whether to include MWEB extension block support (default: True)

    Returns:
        Block template JSON response
    """
    # Litecoin supports both SegWit and MWEB (Mimblewimble Extension Blocks)
    rules = ["segwit"]
    if include_mweb:
        rules.append("mweb")

    data = {
        "jsonrpc": "2.0",
        "id": "0",
        "method": "getblocktemplate",
        "params": [{"rules": rules}],
    }
    async with session.post(node_url, data=json.dumps(data)) as resp:
        return await resp.json()
