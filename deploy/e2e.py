"""Deploy MiniEscrow on GenLayer studionet and run one job end to end (keys never printed)."""
import json, os, sys, time
from pathlib import Path
from genlayer_py import create_client
from genlayer_py.chains import studionet
from eth_account import Account

# Two throwaway Studio-network accounts. Put each private key in a file (never commit them):
#   CLIENT_KEY_FILE=client.key WORKER_KEY_FILE=worker.key python deploy/e2e.py deploy|post|submit|check
client_acct = Account.from_key(open(os.environ.get("CLIENT_KEY_FILE", "client.key")).read().strip())
worker_acct = Account.from_key(open(os.environ.get("WORKER_KEY_FILE", "worker.key")).read().strip())
STATE = Path(__file__).with_name("e2e-state.json")
st = json.loads(STATE.read_text()) if STATE.exists() else {}
J = lambda o: json.loads(json.dumps(o, default=str))

def wait(c, h, n=36):
    t = {}
    for _ in range(n):
        t = J(c.get_transaction(transaction_hash=h))
        if t.get("result_name") and t["result_name"] != "IDLE" and t.get("txExecutionResultName") not in (None, "NOT_VOTED"):
            return t
        time.sleep(5)
    return t

step = sys.argv[1]
if step == "deploy":
    c = create_client(chain=studionet, account=client_acct)
    code = (Path(__file__).resolve().parent.parent / "contracts" / "mini_escrow.py").read_text()
    h = c.deploy_contract(code=code, args=[], fees=c.estimate_transaction_fees())
    r = J(c.wait_for_transaction_receipt(transaction_hash=h, interval=5000, retries=40))
    st["deploy_tx"] = h
    st["address"] = r.get("data", {}).get("contract_address") or r.get("to_address") or r.get("recipient")
    print({k: r.get(k) for k in ("status_name", "result_name", "txExecutionResultName")}, st["address"])
elif step == "post":
    c = create_client(chain=studionet, account=client_acct)
    h = c.write_contract(address=st["address"], function_name="post_job", args=[
        "Write the README for gl-sentinel, a health-alert tool for GenLayer validator nodes.",
        ["Explains how to install the tool", "Shows at least one command-line usage example", "States the software license"]],
        value=10**18, fees=c.estimate_transaction_fees())
    t = wait(c, h); st["post_tx"] = h
    print(t.get("result_name"), t.get("txExecutionResultName"))
    print(c.read_contract(address=st["address"], function_name="get_job", args=[]))
elif step == "submit":
    c = create_client(chain=studionet, account=worker_acct)
    h = c.write_contract(address=st["address"], function_name="submit", args=[
        "https://raw.githubusercontent.com/kashyapjii/genlayer-validator-sentinel/main/README.md"],
        fees=c.estimate_transaction_fees())
    st["submit_tx"] = h; print("tx", h)
elif step == "check":
    c = create_client(chain=studionet, account=worker_acct)
    t = wait(c, st["submit_tx"], 30)
    print(t.get("result_name"), t.get("txExecutionResultName"), t.get("status_name"))
    print(c.read_contract(address=st["address"], function_name="get_job", args=[]))
    print("credit", c.read_contract(address=st["address"], function_name="get_credit", args=[worker_acct.address]))
STATE.write_text(json.dumps(st, indent=1))
