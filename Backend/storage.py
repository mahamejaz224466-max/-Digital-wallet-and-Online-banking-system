import json
import os
from Backend.transaction import Transaction
from Backend.account import AsaanWallet, MerchantWallet

class StorageEngine:
    def __init__(self, filepath="pakpay_data.json"):
        self.filepath = filepath

    def load_accounts(self):
        if not os.path.exists(self.filepath):
            return {}

        with open(self.filepath, "r", encoding="utf-8") as file:
            raw_data = json.load(file)

        accounts = {}
        for mobile, data in raw_data.items():
            tx_list = [Transaction.from_dict(item) for item in data.get("transactions", [])]
            acc_type = data.get("account_type", "Asaan Wallet")

            if acc_type == "Merchant Wallet":
                wallet = MerchantWallet(
                    mobile_number=data["mobile_number"],
                    owner_name=data["owner_name"],
                    cnic=data["cnic"],
                    mpin=data["mpin"],
                    balance=data["balance"],
                    is_frozen=data.get("is_frozen", False),
                    transactions=tx_list,
                    beneficiaries=data.get("beneficiaries", [])
                )
            else:
                wallet = AsaanWallet(
                    mobile_number=data["mobile_number"],
                    owner_name=data["owner_name"],
                    cnic=data["cnic"],
                    mpin=data["mpin"],
                    balance=data["balance"],
                    is_frozen=data.get("is_frozen", False),
                    transactions=tx_list,
                    beneficiaries=data.get("beneficiaries", [])
                )
            accounts[mobile] = wallet

        return accounts

    def save_accounts(self, accounts):
        serialized = {mobile: acc.to_dict() for mobile, acc in accounts.items()}
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(serialized, file, indent=4)
