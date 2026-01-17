# =====================================================================
# 🧠 simple_ai_controller.py — AI-SDN Ryu Controller (Final Gold Build)
# Production-stable for Eventlet + Python 3.10+
# Includes policy auto-loader & async backend communication
# =====================================================================

import os, sys, logging, traceback, time
os.environ["EVENTLET_NO_GREENDNS"] = "1"

# ---------------------------------------------------------------------
# 🩹 Compatibility patches (Python 3.10+, Eventlet, collections)
# ---------------------------------------------------------------------
import collections
if not hasattr(collections, "MutableMapping"):
    import collections.abc
    collections.MutableMapping = collections.abc.MutableMapping
    collections.MutableSet = collections.abc.MutableSet
    collections.Sequence = collections.abc.Sequence

import builtins
try:
    if isinstance(getattr(builtins, "TimeoutError", None), type):
        setattr(builtins.TimeoutError, "is_timeout", property(lambda _: True))
except Exception:
    pass

# ---------------------------------------------------------------------
# 🧩 Import Eventlet safely
# ---------------------------------------------------------------------
import eventlet
eventlet.monkey_patch(socket=True, select=True, time=True, thread=True)

# ---------------------------------------------------------------------
# 🧠 Ryu + Networking
# ---------------------------------------------------------------------
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, ipv4
import requests, yaml, json

# =====================================================================
# 🧩 AI-SDN Controller Definition
# =====================================================================
class SimpleAIController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(SimpleAIController, self).__init__(*args, **kwargs)

        self.backend_url = os.getenv("BACKEND_URL", "http://backend:5000")
        self.policy_path = os.getenv("POLICY_PATH", "/policies/policy.yml")
        self.policy = {}
        self.last_policy_load = 0
        self.reload_interval = 60  # seconds

        self.logger.setLevel(logging.INFO)
        self.logger.info("🚀 AI-SDN Controller starting up...")
        self.logger.info(f"🧠 Backend: {self.backend_url}")
        self.logger.info(f"📜 Policy File: {self.policy_path}")

        self._load_policy()

    # -----------------------------------------------------------------
    # 🔁 Auto policy loader (every 60s)
    # -----------------------------------------------------------------
    def _load_policy(self, force=False):
        try:
            if force or (time.time() - self.last_policy_load > self.reload_interval):
                with open(self.policy_path, "r") as f:
                    self.policy = yaml.safe_load(f) or {}
                self.last_policy_load = time.time()
                self.logger.info("✅ Policy loaded/refreshed successfully.")
        except FileNotFoundError:
            self.logger.warning(f"⚠️ Policy file not found at {self.policy_path}")
        except Exception as e:
            self.logger.error(f"💥 Policy load error: {e}")

    # -----------------------------------------------------------------
    # 🔌 Switch connection handler
    # -----------------------------------------------------------------
    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        dp = ev.msg.datapath
        ofp = dp.ofproto
        parser = dp.ofproto_parser

        self.logger.info(f"🔗 Switch connected — DPID: {dp.id}")

        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofp.OFPP_CONTROLLER, ofp.OFPCML_NO_BUFFER)]
        inst = [parser.OFPInstructionActions(ofp.OFPIT_APPLY_ACTIONS, actions)]
        mod = parser.OFPFlowMod(datapath=dp, priority=0, match=match, instructions=inst)
        dp.send_msg(mod)
        self.logger.info("✅ Installed table-miss rule")

    # -----------------------------------------------------------------
    # 📦 Packet-in handler
    # -----------------------------------------------------------------
    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        try:
            msg = ev.msg
            dp = msg.datapath
            pkt = packet.Packet(msg.data)
            eth = pkt.get_protocols(ethernet.ethernet)[0]

            # Skip LLDP packets
            if eth.ethertype == 0x88cc:
                return

            in_port = msg.match.get("in_port", 0)
            ip_pkt = pkt.get_protocol(ipv4.ipv4)
            src, dst = eth.src, eth.dst

            self.logger.debug(f"📦 PacketIn: {src} → {dst} (port {in_port})")
            self._load_policy()

            action = self._apply_policy(src, dst, dp.id)
            self.logger.info(f"🎯 Policy decision: {action}")

            eventlet.spawn_n(self._notify_backend, src, dst, dp.id, action)

        except Exception as e:
            self.logger.error(f"💥 Packet processing error: {e}")
            traceback.print_exc()

    # -----------------------------------------------------------------
    # 🤖 Apply AI policy (example)
    # -----------------------------------------------------------------
    def _apply_policy(self, src, dst, switch_id):
        try:
            rules = self.policy.get("rules", [])
            for r in rules:
                if r.get("src") == src and r.get("dst") == dst:
                    return r.get("action", "forward")
            return "default_forward"
        except Exception as e:
            self.logger.warning(f"⚠️ Policy evaluation error: {e}")
            return "fallback_forward"

    # -----------------------------------------------------------------
    # 🌐 Notify backend (async)
    # -----------------------------------------------------------------
    def _notify_backend(self, src, dst, switch, action):
        data = {"src": src, "dst": dst, "switch": switch, "action": action}
        try:
            res = requests.post(f"{self.backend_url}/sdn/event",
                                json=data, timeout=2)
            if res.status_code == 200:
                self.logger.debug("📡 Backend acknowledged.")
            else:
                self.logger.warning(f"⚠️ Backend returned {res.status_code}")
        except Exception as e:
            self.logger.warning(f"⚠️ Backend communication failed: {e}")
