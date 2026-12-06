
from data.storage import load_records, save_records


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

    # Reopen NCR if CAPA is not effective
    if result == "not_effective":

        ncr_records = load_records()

        for ncr in ncr_records:

            if ncr.get("ncr_id") == capa["ncr_id"]:

                current_status = ncr["status"]

                ncr["status"] = "investigating"

                if "transition_log" not in ncr:
                    ncr["transition_log"] = []

                ncr["transition_log"].append({
                    "from_status": current_status,
                    "to_status": "investigating",
                    "actor": owner,
                    "time": verified_at.isoformat()
                })

                save_records(ncr_records)
                break

    return capa
