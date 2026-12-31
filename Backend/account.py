from abc import ABC, abstractmethod
from datetime import datetime
from Backend.transaction import Transaction


class WalletAccount(ABC):
    def __init__(self, mobile_number, owner_name, cnic, mpin, balance=0.0, is_frozen=False, transactions=None, beneficiaries=None):
        self.mobile_number = mobile_number
        self.owner_name = owner_name
        self.cnic = cnic
        self.__mpin = str(mpin)
        self.__balance = float(balance)
        self.is_frozen = is_frozen
        self.transactions = transactions if transactions is not None else []
        self.beneficiaries = beneficiaries if beneficiaries is not None else []

    def get_balance(self):
        return self.__balance

    def verify_mpin(self, entered_mpin):
        return self.__mpin == str(entered_mpin)

    def change_mpin(self, old_mpin, new_mpin):
        if not self.verify_mpin(old_mpin):
            return False, "Incorrect current MPIN."
        if len(str(new_mpin)) != 4 or not str(new_mpin).isdigit():
            return False, "New MPIN must be 4 digits."
        if str(old_mpin) == str(new_mpin):
            return False, "New MPIN cannot be the same as old MPIN."
        self.__mpin = str(new_mpin)
        return True, "MPIN updated successfully."

    def toggle_freeze(self, mpin):
        if not self.verify_mpin(mpin):
            return False, "Invalid MPIN."
        self.is_frozen = not self.is_frozen
        state = "frozen" if self.is_frozen else "unfrozen"
        return True, f"Wallet is now {state}."

    def get_today_outgoing(self):
        today = datetime.now().strftime("%Y-%m-%d")
        outgoing_types = ["Wallet Transfer", "Bank Transfer (IBFT)", "EasyLoad", "Utility Bill"]
        total = 0.0
        for tx in self.transactions:
            if tx.timestamp.startswith(today) and tx.tx_type in outgoing_types:
                total += tx.amount
        return total

    def add_cash(self, amount, source="Bank Card"):
        if self.is_frozen:
            return False, "Wallet is frozen. Unfreeze first.", None
        if amount <= 0:
            return False, "Amount must be greater than zero.", None
        self.__balance += float(amount)
        tx = Transaction("Cash Deposit", amount, source)
        self.transactions.insert(0, tx)
        return True, f"Rs. {amount:,.2f} added successfully.", tx

    def receive_money(self, amount, sender_info):
        self.__balance += float(amount)
        tx = Transaction("Money Received", amount, sender_info)
        self.transactions.insert(0, tx)
        return tx

    def debit_amount(self, amount, tx_type, receiver, mpin):
        if self.is_frozen:
            return False, "Wallet is frozen. Transactions are blocked.", None
        if not self.verify_mpin(mpin):
            return False, "Invalid 4-digit MPIN.", None
        if amount <= 0:
            return False, "Amount must be greater than zero.", None

        fee = self.calculate_fee(amount, tx_type)
        total_deduction = float(amount) + fee

        if self.get_today_outgoing() + amount > self.get_daily_limit():
            return False, f"Daily limit of Rs. {self.get_daily_limit():,.0f} exceeded.", None

        if total_deduction > self.__balance:
            return False, f"Insufficient balance. Required Rs. {total_deduction:,.2f}.", None

        self.__balance -= total_deduction
        tx = Transaction(tx_type, amount, receiver)
        self.transactions.insert(0, tx)

        if fee > 0:
            fee_tx = Transaction("Service Fee", fee, "PakPay Charges")
            self.transactions.insert(0, fee_tx)

        return True, "Transaction successful.", tx

    @abstractmethod
    def get_account_type(self):
        pass

    @abstractmethod
    def get_daily_limit(self):
        pass

    @abstractmethod
    def calculate_fee(self, amount, tx_type):
        pass

    def to_dict(self):
        return {
            "account_type": self.get_account_type(),
            "mobile_number": self.mobile_number,
            "owner_name": self.owner_name,
            "cnic": self.cnic,
            "mpin": self.__mpin,
            "balance": self.__balance,
            "is_frozen": self.is_frozen,
            "beneficiaries": self.beneficiaries,
            "transactions": [tx.to_dict() for tx in self.transactions]
        }


class AsaanWallet(WalletAccount):
    def get_account_type(self):
        return "Asaan Wallet"

    def get_daily_limit(self):
        return 50000.0

    def calculate_fee(self, amount, tx_type):
        if tx_type == "Bank Transfer (IBFT)" and amount > 25000:
            return round(amount * 0.001, 2)
        return 0.0


class MerchantWallet(WalletAccount):
    def get_account_type(self):
        return "Merchant Wallet"

    def get_daily_limit(self):
        return 500000.0

    def calculate_fee(self, amount, tx_type):
        if tx_type in ["Wallet Transfer", "Bank Transfer (IBFT)"]:
            return round(amount * 0.005, 2)
        return 0.0
