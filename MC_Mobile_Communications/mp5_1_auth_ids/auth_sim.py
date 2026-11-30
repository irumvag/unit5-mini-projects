"""Mini Project 5.1 Part A - Cellular-style challenge-response mutual authentication.

Simplified, conceptual model of GSM A3/A8 and 3G/4G/5G AKA (Unit 5, Section 5.2).
Python standard library only. Every entity is an in-memory object; nothing touches a network.

Run:  python3 auth_sim.py [seed]
"""
import hashlib
import hmac
import secrets
import sys


# ---------------------------------------------------------------- primitives
def generate_rand() -> bytes:
    """Fresh, unpredictable 16-byte challenge (RAND). Only HomeNetwork calls this."""
    return secrets.token_bytes(16)


def compute_response(K: bytes, RAND: bytes) -> bytes:
    """A3-style response (SRES/RES stand-in): HMAC-SHA256(K, RAND).

    Why forgery is infeasible: HMAC-SHA256 is a one-way *keyed pseudorandom function*.
    Seeing any number of (RAND, response) pairs reveals nothing usable about K (recovering
    K would require ~2^256 work), and the output for an unseen RAND2 is indistinguishable
    from random to anyone who lacks K - so it cannot be predicted from past pairs.
    """
    return hmac.new(K, RAND, hashlib.sha256).digest()


def derive_session_key(K: bytes, RAND: bytes) -> bytes:
    """A8-style session key (Kc / CK,IK stand-in). The distinct label makes it
    cryptographically independent from the response even though both come from K."""
    return hmac.new(K, b"SESSIONKEY" + RAND, hashlib.sha256).digest()


def compute_network_token(K: bytes, RAND: bytes) -> bytes:
    """Lab Task 3: network-to-device proof (AUTN/MAC stand-in), different label again."""
    return hmac.new(K, b"NETWORKAUTH" + RAND, hashlib.sha256).digest()


# ---------------------------------------------------------------- entities
class Channel:
    """The air interface. Records every message that is 'sent' so we can prove
    that K and the session key never cross it."""

    def __init__(self):
        self.log = []

    def send(self, sender, name, value):
        self.log.append((sender, name, value))
        return value


class Device:
    """UE + SIM/USIM holding K (Ki)."""

    def __init__(self, K):
        self._K = K
        self.session_key = None

    def respond(self, RAND, network_token=None):
        if network_token is not None:  # mutual authentication (UMTS+ improvement)
            if not hmac.compare_digest(network_token, compute_network_token(self._K, RAND)):
                raise PermissionError("Device rejected network: bad network token (fake base station?)")
        self.session_key = derive_session_key(self._K, RAND)
        return compute_response(self._K, RAND)


class HomeNetwork:
    """Operator AuC / HSS / UDM holding the same K."""

    def __init__(self, K, track_replay=False, mutual=False):
        self._K = K
        self.track_replay = track_replay
        self.mutual = mutual
        self.used_rands = set()
        self.session_key = None

    def challenge(self, RAND=None):
        RAND = RAND if RAND is not None else generate_rand()
        if self.track_replay:
            if RAND in self.used_rands:
                raise PermissionError("Network rejected: RAND reused (replay)")
            self.used_rands.add(RAND)
        token = compute_network_token(self._K, RAND) if self.mutual else None
        return RAND, token

    def verify(self, RAND, response):
        ok = hmac.compare_digest(response, compute_response(self._K, RAND))
        if ok:
            self.session_key = derive_session_key(self._K, RAND)
        return ok


class Attacker:
    """Passive eavesdropper: sees only what crossed the channel, has no reference to K."""

    def __init__(self, observed_rand, observed_response):
        self.rand = observed_rand
        self.resp = observed_response

    def replay(self, RAND2):
        return self.resp  # just resend the captured response

    def guess_key_by_inspection(self, RAND2):
        # Naive "inspection": treat observed response/RAND as if they were the key.
        fake_K = hashlib.sha256(self.rand + self.resp).digest()
        return compute_response(fake_K, RAND2)

    def random_guess(self, RAND2):
        return secrets.token_bytes(32)


def h(b, n=16):
    return b.hex()[:n] + "..."


# ---------------------------------------------------------------- scenarios
def main():
    print("=" * 70)
    print("MP 5.1 PART A - Challenge-response authentication (AKA-style)")
    print("=" * 70)
    K = secrets.token_bytes(32)  # pre-shared, provisioned on SIM and in AuC - never sent
    ch = Channel()
    dev, net = Device(K), HomeNetwork(K)

    # 1. Successful run
    RAND, _ = net.challenge()
    ch.send("network", "RAND", RAND)
    res = ch.send("device", "RES", dev.respond(RAND))
    ok = net.verify(RAND, res)
    print("\n[1] Legitimate authentication")
    print(f"  RAND (sent)          = {h(RAND)}")
    print(f"  Device RES (sent)    = {h(res)}")
    print(f"  Network XRES (local) = {h(compute_response(K, RAND))}")
    print(f"  Match (compare_digest): {ok}")
    print(f"  Device session key   = {h(dev.session_key)}")
    print(f"  Network session key  = {h(net.session_key)}")
    print(f"  Session keys identical: {dev.session_key == net.session_key}")
    sent = [v for _, _, v in ch.log]
    print(f"  K on channel? {K in sent}   Session key on channel? {dev.session_key in sent}")
    print(f"  RES != session key (label separation): {res != dev.session_key}")

    # 2. Forgery attempt against fresh RAND2
    atk = Attacker(RAND, res)
    RAND2, _ = net.challenge()
    print("\n[2] Attacker holds one (RAND, RES) pair and faces new RAND2")
    for name, fn in [("replay old RES", atk.replay),
                     ("guess K by inspection", atk.guess_key_by_inspection),
                     ("random 32-byte guess", atk.random_guess)]:
        print(f"  {name:24s} -> accepted: {net.verify(RAND2, fn(RAND2))}")

    # Lab Task 1: replay of the same RAND, with RAND tracking
    print("\n[Lab 1] Replay protection via used-RAND tracking")
    net_r = HomeNetwork(K, track_replay=True)
    R, _ = net_r.challenge()
    r = Device(K).respond(R)
    print(f"  first use of RAND accepted: {net_r.verify(R, r)}")
    try:
        net_r.challenge(R)  # attacker/network bug forces old RAND again
        print("  reuse accepted (BAD)")
    except PermissionError as e:
        print(f"  reuse of same RAND -> {e}")
    print("  Real AKA uses SQN (sequence numbers) inside AUTN so the USIM itself rejects stale vectors.")

    # Lab Task 3: mutual authentication
    print("\n[Lab 3] Mutual authentication (network proves itself to device)")
    net_m = HomeNetwork(K, mutual=True)
    R, tok = net_m.challenge()
    print(f"  genuine network accepted by device: {net_m.verify(R, Device(K).respond(R, tok))}")
    fake_K = secrets.token_bytes(32)
    fake = HomeNetwork(fake_K, mutual=True)  # rogue base station without K
    R, tok = fake.challenge()
    try:
        Device(K).respond(R, tok)
        print("  fake network accepted (BAD)")
    except PermissionError as e:
        print(f"  rogue base station -> {e}")
    print("  GSM A3 is one-way (network checks SIM only) -> IMSI-catcher risk; UMTS AKA added AUTN.")

    # Lab Task 4
    print("\n[Lab 4] Simplifications vs real 5G AKA:")
    for s in ["No SUCI: identity is not concealed with ECIES public-key encryption",
              "No standardised MILENAGE/TUAK - plain HMAC-SHA256 instead",
              "No SQN, anonymity key (AK) or synchronisation-failure (AUTS) handling",
              "No key hierarchy (KAUSF -> KSEAF -> KAMF -> KgNB, NAS/RRC/UP keys)",
              "No serving-network binding / home-network confirmation (RES* / HXRES*)",
              "No ciphering or integrity protection of the following traffic"]:
        print(f"  - {s}")


if __name__ == "__main__":
    main()
