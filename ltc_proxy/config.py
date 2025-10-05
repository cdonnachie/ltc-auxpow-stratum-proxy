from dataclasses import dataclass
import os
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()


@dataclass
class Settings:
    # Initialize with None to force reading from environment in __post_init__
    ip: str = "0.0.0.0"
    port: int = 0
    # Litecoin (parent chain) settings
    rpcip: str = ""
    rpcport: int = 0
    rpcuser: str = ""
    rpcpass: str = ""
    # Dogecoin (aux chain 1) settings
    aux_rpcip: str = ""
    aux_rpcport: int = 0
    aux_rpcuser: str = ""
    aux_rpcpass: str = ""
    aux_address: str = ""
    # Meowcoin (aux chain 2) settings
    mewc_rpcip: str = ""
    mewc_rpcport: int = 0
    mewc_rpcuser: str = ""
    mewc_rpcpass: str = ""
    mewc_address: str = ""
    proxy_signature: str = ""
    use_easier_target: bool = False
    testnet: bool = False
    jobs: bool = False
    verbose: bool = False
    debug_shares: bool = False
    enable_zmq: bool = False
    ltc_zmq_endpoint: str = ""
    doge_zmq_endpoint: str = ""
    mewc_zmq_endpoint: str = ""
    share_difficulty_divisor: float = 1000.0
    discord_webhook: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    enable_dashboard: bool = False
    dashboard_port: int = 8080
    enable_database: bool = False
    # Variable difficulty (per-miner) settings
    enable_vardiff: bool = False
    vardiff_target_interval: float = 15.0
    # Adjusted defaults for LTC/DOGE/MEWC scrypt mining
    vardiff_min_difficulty: float = 0.00001
    vardiff_max_difficulty: float = 100000.0  # Litecoin has much higher difficulty
    vardiff_retarget_shares: int = 20
    vardiff_retarget_time: float = 300.0
    vardiff_up_step: float = 2.0
    vardiff_down_step: float = 0.5
    vardiff_ema_alpha: float = 0.3
    vardiff_inactivity_lower: float = 90.0
    vardiff_inactivity_multiples: float = 6.0
    vardiff_inactivity_drop_factor: float = 0.5
    vardiff_state_path: str = "data/vardiff_state.json"
    vardiff_warm_start_minutes: int = 60
    vardiff_chain_headroom: float = (
        0.9  # fraction of chain difficulty used as upper cap
    )

    def __post_init__(self):
        """Load settings from environment variables at instance creation time"""
        self.port = int(os.getenv("STRATUM_PORT", "54321"))
        # Litecoin (parent chain) configuration
        self.rpcip = os.getenv("LTC_RPC_HOST", os.getenv("LTC_RPC_IP", "litecoin"))
        self.rpcport = int(os.getenv("LTC_RPC_PORT", "9332"))
        self.rpcuser = os.getenv("LTC_RPC_USER", "")
        self.rpcpass = os.getenv("LTC_RPC_PASS", "")
        # Dogecoin (aux chain 1) configuration
        self.aux_rpcip = os.getenv("DOGE_RPC_HOST", os.getenv("DOGE_RPC_IP", "dogecoin"))
        self.aux_rpcport = int(os.getenv("DOGE_RPC_PORT", "22555"))
        self.aux_rpcuser = os.getenv("DOGE_RPC_USER", "")
        self.aux_rpcpass = os.getenv("DOGE_RPC_PASS", "")
        self.aux_address = os.getenv("DOGE_WALLET_ADDRESS", "")
        # Meowcoin (aux chain 2) configuration
        self.mewc_rpcip = os.getenv("MEWC_RPC_HOST", os.getenv("MEWC_RPC_IP", "meowcoin"))
        self.mewc_rpcport = int(os.getenv("MEWC_RPC_PORT", "8766"))
        self.mewc_rpcuser = os.getenv("MEWC_RPC_USER", "")
        self.mewc_rpcpass = os.getenv("MEWC_RPC_PASS", "")
        self.mewc_address = os.getenv("MEWC_WALLET_ADDRESS", "")
        self.proxy_signature = os.getenv("PROXY_SIGNATURE", "/ltc-doge-mewc-stratum-proxy/")
        self.use_easier_target = (
            os.getenv("USE_EASIER_TARGET", "true").lower() == "true"
        )
        self.testnet = os.getenv("TESTNET", "false").lower() == "true"
        self.jobs = os.getenv("SHOW_JOBS", "false").lower() == "true"
        self.verbose = os.getenv("VERBOSE", "false").lower() == "true"
        self.debug_shares = os.getenv("DEBUG_SHARES", "false").lower() == "true"
        # ZMQ Configuration - read at instance creation time
        self.enable_zmq = os.getenv("ENABLE_ZMQ", "true").lower() == "true"
        self.ltc_zmq_endpoint = os.getenv("LTC_ZMQ_ENDPOINT", "tcp://litecoin:28332")
        self.doge_zmq_endpoint = os.getenv("DOGE_ZMQ_ENDPOINT", "tcp://dogecoin:28332")
        self.mewc_zmq_endpoint = os.getenv("MEWC_ZMQ_ENDPOINT", "tcp://meowcoin:28332")
        # Share difficulty divisor: share_diff = network_diff / divisor
        # Higher value = easier shares = more frequent submissions
        # 1.0 = only blocks, 1000.0 = balanced, 10000.0 = very frequent
        self.share_difficulty_divisor = float(
            os.getenv("SHARE_DIFFICULTY_DIVISOR", "1000.0")
        )
        # Notification settings
        self.discord_webhook = os.getenv("DISCORD_WEBHOOK_URL", "")
        self.telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
        # Dashboard settings
        self.enable_dashboard = os.getenv("ENABLE_DASHBOARD", "false").lower() == "true"
        self.dashboard_port = int(os.getenv("DASHBOARD_PORT", "8080"))
        self.enable_database = os.getenv("ENABLE_DATABASE", "false").lower() == "true"
        # VarDiff settings
        self.enable_vardiff = os.getenv("ENABLE_VARDIFF", "false").lower() == "true"
        try:
            self.vardiff_target_interval = float(
                os.getenv("VARDIFF_TARGET_SHARE_TIME", "15.0")
            )
        except ValueError:
            self.vardiff_target_interval = 15.0
        # Extended vardiff tunables
        self.vardiff_min_difficulty = float(
            os.getenv("VARDIFF_MIN_DIFFICULTY", "0.00001")
        )
        self.vardiff_max_difficulty = float(os.getenv("VARDIFF_MAX_DIFFICULTY", "0.1"))
        self.vardiff_retarget_shares = int(os.getenv("VARDIFF_RETARGET_SHARES", "20"))
        self.vardiff_retarget_time = float(os.getenv("VARDIFF_RETARGET_TIME", "300.0"))
        self.vardiff_up_step = float(os.getenv("VARDIFF_UP_STEP", "2.0"))
        self.vardiff_down_step = float(os.getenv("VARDIFF_DOWN_STEP", "0.5"))
        self.vardiff_ema_alpha = float(os.getenv("VARDIFF_EMA_ALPHA", "0.3"))
        self.vardiff_inactivity_lower = float(
            os.getenv("VARDIFF_INACTIVITY_LOWER", "90.0")
        )
        self.vardiff_inactivity_multiples = float(
            os.getenv("VARDIFF_INACTIVITY_MULTIPLES", "6.0")
        )
        self.vardiff_inactivity_drop_factor = float(
            os.getenv("VARDIFF_INACTIVITY_DROP_FACTOR", "0.5")
        )
        self.vardiff_state_path = os.getenv(
            "VARDIFF_STATE_PATH", "data/vardiff_state.json"
        )
        self.vardiff_warm_start_minutes = int(
            os.getenv("VARDIFF_WARM_START_MINUTES", "60")
        )
        try:
            self.vardiff_chain_headroom = float(
                os.getenv("VARDIFF_CHAIN_HEADROOM", "0.9")
            )
            if self.vardiff_chain_headroom <= 0 or self.vardiff_chain_headroom > 1:
                self.vardiff_chain_headroom = 0.9
        except ValueError:
            self.vardiff_chain_headroom = 0.9

    @property
    def node_url(self) -> str:
        return f"http://{self.rpcuser}:{self.rpcpass}@{self.rpcip}:{self.rpcport}"

    @property
    def aux_url(self) -> str | None:
        if (
            self.aux_rpcuser
            and self.aux_rpcpass
            and self.aux_rpcip
            and self.aux_rpcport
        ):
            return f"http://{self.aux_rpcuser}:{self.aux_rpcpass}@{self.aux_rpcip}:{self.aux_rpcport}"
        return None

    @property
    def mewc_url(self) -> str | None:
        if (
            self.mewc_rpcuser
            and self.mewc_rpcpass
            and self.mewc_rpcip
            and self.mewc_rpcport
        ):
            return f"http://{self.mewc_rpcuser}:{self.mewc_rpcpass}@{self.mewc_rpcip}:{self.mewc_rpcport}"
        return None
