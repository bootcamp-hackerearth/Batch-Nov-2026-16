
def verify_effectiveness(capa, owner, result, evidence, verified_at):

    # Check whether CAPA is implemented
    if capa["status"] != "Implemented":
        raise ValueError("CAPA must be implemented first")

    # Check whether the effectiveness check date has arrived
    if verified_at < capa["effectiveness_check_due"]:
        raise ValueError("Effectiveness check date has not arrived")

    # Check whether the person is the CAPA owner
    if owner != capa["owner"]:
        raise ValueError("Only the CAPA owner can verify effectiveness")

    # Check verification result
    if result not in ["effective", "not_effective"]:
        raise ValueError("Invalid effectiveness result")

    # Check evidence
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Evidence is required")

    # Store verification details
    capa["effectiveness_result"] = result
    capa["evidence"] = evidence
    capa["verified_at"] = verified_at

    return capa
