"""Direct-mode tests: run the contract in-process, with the web and the LLM mocked.
Run:  pytest tests/direct -v
"""
import json

CONTRACT = "contracts/mini_escrow.py"
REWARD = 2 * 10**18  # 2 GEN in wei
CRITERIA = ["Explains how to install the tool", "Shows a usage example", "States the license"]
URL = "https://example.com/readme"
# Pin the GenVM release the direct runner downloads. Without it, gltest picks the newest
# GitHub release, which may be a pre-release without the runner this contract pins.
SDK = "v0.2.16"


def hex_of(a):
    if hasattr(a, "as_hex"):
        return a.as_hex
    from genlayer.py.types import Address
    return Address(a).as_hex


def posted(vm, deploy, client):
    c = deploy(CONTRACT, sdk_version=SDK)
    vm.sender = client
    vm.value = REWARD
    c.post_job("Write a README for mycli", CRITERIA)
    vm.value = 0
    return c


def judge_says(vm, met, reason="checked"):
    vm.clear_mocks()
    vm.mock_web(r".*example\.com.*", {"status": 200, "body": "# mycli\npip install mycli\nmycli run\nMIT"})
    vm.mock_llm(r".*You review paid work.*", json.dumps({"met": met, "reason": reason}))


def test_post_job_locks_reward(direct_vm, direct_deploy, direct_alice):
    c = posted(direct_vm, direct_deploy, direct_alice)
    job = c.get_job()
    assert job["status"] == "open"
    assert job["reward"] == REWARD
    assert job["criteria"] == CRITERIA


def test_post_job_needs_value(direct_vm, direct_deploy, direct_alice):
    c = direct_deploy(CONTRACT, sdk_version=SDK)
    direct_vm.sender = direct_alice
    with direct_vm.expect_revert("Send GEN as the reward"):
        c.post_job("t", CRITERIA)


def test_passing_work_is_paid(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, True, True])
    direct_vm.sender = direct_bob
    assert c.submit(URL)["passed"] is True
    assert c.get_job()["status"] == "paid"
    assert c.get_job()["worker"] == hex_of(direct_bob)
    assert c.get_credit(hex_of(direct_bob)) == REWARD


def test_failing_work_stays_open(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, False, True], "no usage example")
    direct_vm.sender = direct_bob
    res = c.submit(URL)
    assert res == {"met": [True, False, True], "passed": False, "reason": "no usage example"}
    assert c.get_job()["status"] == "open"
    assert c.get_credit(hex_of(direct_bob)) == 0


def test_client_cannot_pay_themselves(direct_vm, direct_deploy, direct_alice):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, True, True])
    with direct_vm.expect_revert("Client cannot submit"):
        c.submit(URL)


def test_bad_llm_answer_reverts(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True])  # wrong number of answers
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("BAD_LLM_ANSWER"):
        c.submit(URL)


def test_validators_agree_on_same_verdict(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, True, True])
    direct_vm.sender = direct_bob
    c.submit(URL)
    assert direct_vm.run_validator() is True


def test_validator_rejects_a_different_verdict(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, True, True])
    direct_vm.sender = direct_bob
    c.submit(URL)
    judge_says(direct_vm, [True, False, True])  # this validator's LLM disagrees
    assert direct_vm.run_validator() is False


def test_withdraw_once(direct_vm, direct_deploy, direct_alice, direct_bob):
    c = posted(direct_vm, direct_deploy, direct_alice)
    judge_says(direct_vm, [True, True, True])
    direct_vm.sender = direct_bob
    c.submit(URL)
    c.withdraw()
    assert c.get_credit(hex_of(direct_bob)) == 0
    with direct_vm.expect_revert("Nothing to withdraw"):
        c.withdraw()
