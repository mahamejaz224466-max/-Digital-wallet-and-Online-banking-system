from Backend.account import WalletAccount
from Backend.transaction import Transaction
class PaymentService:
    TELCO_NETWORKS = ["Jazz", "Zong", "Telenor", "Ufone"]
    UTILITY_COMPANIES = ["LESCO (Electricity)", "K-Electric", "SNGPL (Gas)", "PTCL (Internet)", "WASA (Water)"]

    def __init__(self, accounts, storage):
        self.accounts = accounts
        self.storage = storage

    def send_easyload(self, mobile, network, target_number, amount, mpin):
        account = self.accounts.get(mobile)
        if not account:
            return False, "Account not found.", None
        if network not in self.TELCO_NETWORKS:
            return False, "Invalid mobile network.", None
        if len(target_number) != 11 or not target_number.startswith("03") or not target_number.isdigit():
            return False, "Enter a valid 11-digit mobile number (03XXXXXXXXX).", None
        if amount < 50:
            return False, "Minimum EasyLoad amount is Rs. 50.", None

        receiver_label = f"{network} ({target_number})"
        success, msg, tx = account.debit_amount(amount, "EasyLoad", receiver_label, mpin)

        if success:
            self.storage.save_accounts(self.accounts)

        return success, msg, tx

    def pay_utility_bill(self, mobile, company, consumer_id, amount, mpin):
        account = self.accounts.get(mobile)
        if not account:
            return False, "Account not found.", None
        if company not in self.UTILITY_COMPANIES:
            return False, "Invalid utility company.", None
        if len(consumer_id.strip()) < 8:
            return False, "Consumer reference number must be at least 8 characters.", None

        receiver_label = f"{company} - {consumer_id.strip()}"
        success, msg, tx = account.debit_amount(amount, "Utility Bill", receiver_label, mpin)

        if success:
            self.storage.save_accounts(self.accounts)

        return success, msg, tx

    def add_beneficiary(self, mobile, nickname, category, identifier):
        account = self.accounts.get(mobile)
        if not account:
            return False, "Account not found."
        if not nickname.strip() or not identifier.strip():
            return False, "Nickname and account details are required."

        for item in account.beneficiaries:
            if item["identifier"] == identifier.strip() and item["category"] == category:
                return False, "Beneficiary already saved."

        account.beneficiaries.append({
            "nickname": nickname.strip(),
            "category": category,
            "identifier": identifier.strip()
        })
        self.storage.save_accounts(self.accounts)
        return True, "Beneficiary saved successfully."

    def remove_beneficiary(self, mobile, index):
        account = self.accounts.get(mobile)
        if account and 0 <= index < len(account.beneficiaries):
            account.beneficiaries.pop(index)
            self.storage.save_accounts(self.accounts)
            return True, "Beneficiary removed."
        return False, "Could not remove beneficiary."
