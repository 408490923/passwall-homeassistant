"""Constants for OpenWRT Passwall integration."""
from homeassistant.const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
)

DOMAIN = "openwrt_passwall"

DEFAULT_PORT = 22

DEFAULT_SCAN_INTERVAL = 5

API_ENDPOINT = "/cgi-bin/luci/admin/vpn/passwall"
STATUS_ENDPOINT = "/cgi-bin/luci/admin/vpn/passwall/status"
SWITCH_ENDPOINT = "/cgi-bin/luci/admin/vpn/passwall/switch"