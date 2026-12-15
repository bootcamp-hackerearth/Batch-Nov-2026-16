
class NCR:
    def __init__(self, data):
        self.source=data.get("source")
        self.item_id=data.get("item_id")
        self.lot_id=data.get("lot_id")
        self.serial_no=data.get("serial_no")
        self.quantity=data.get("quantity")
        self.severity=data.get("severity")
        self.description=data.get("description")
        self.detected_by=data.get("detected_by")

    def check(self):

        if self.source not in ("incoming", "in_process", "final", "customer", "audit"):
            return "invalid source"

        if self.severity not in ("minor", "major", "critical"):
            return "invalid severity"

        if not self.item_id or not self.description or not self.detected_by:
            return "item_id, description and detected_by are required"

        if not isinstance(self.quantity, (int, float)) or self.quantity <= 0:
            return "quantity must be a number above 0"

        if self.source=="final" and not self.lot_id and not self.serial_no:
            return "final source needs lot_id or serial_no"

        return ""
