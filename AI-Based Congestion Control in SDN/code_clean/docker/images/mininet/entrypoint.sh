#!/usr/bin/env bash
set -euo pipefail

# Start Open vSwitch if not running
if ! /usr/share/openvswitch/scripts/ovs-ctl status >/dev/null 2>&1; then
  /usr/share/openvswitch/scripts/ovs-ctl start --system-id=random
fi

# Make sure OVS is responsive
ovs-vsctl --version >/dev/null 2>&1 || {
  echo "OVS not available"; exit 1;
}

# Optional: ensure OpenFlow13 default for created bridges (best-effort)
ovs-vsctl --no-wait set Bridge br0 protocols=OpenFlow13 >/dev/null 2>&1 || true

# Hand off to the requested command (default: bash)
exec "$@"
