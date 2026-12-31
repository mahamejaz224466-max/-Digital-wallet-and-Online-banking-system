from datetime import datetime
import random

class Transaction:
    def __init__(self, tx_type, amount, receiver, status="Success", tid=None, timestamp=None):
        self.tid = tid if tid else f"TID-{random.randint(10000000, 99999999)}"
        self.tx_type = tx_type
        self.amount = float(amount)
        self.receiver = receiver
        self.status = status
        self.timestamp = timestamp if timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {
            "tid": self.tid,
            "tx_type": self.tx_type,
            "amount": self.amount,
            "receiver": self.receiver,
            "status": self.status,
            "timestamp": self.timestamp
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            tx_type=data["tx_type"],
            amount=data["amount"],
            receiver=data["receiver"],
            status=data.get("status", "Success"),
            tid=data.get("tid"),
            timestamp=data.get("timestamp")
        )
