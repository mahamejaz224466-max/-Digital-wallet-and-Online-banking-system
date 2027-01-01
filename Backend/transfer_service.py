from Backend.account import WalletAccount
from Backend.transaction import Transaction
class TransferService:
    SUPPORTED_BANKS = ["HBL (Habib Bank Limited)", "Meezan Bank", "Bank Alfalah", "UBL (United Bank Limited)", "MCB (Muslim Commercial Bank)", "Allied Bank","BOP (Bank of Punjab)"]

    def __init__(self, accounts, storage):
        self.accounts = accounts
        self.storage = storage

    def transfer_to_wallet(self, sender_mobile, receiver_mobile, amount, mpin):
        sender = self.accounts.get(sender_mobile)
        receiver = self.accounts.get(receiver_mobile)

        if not sender:
            return False, "Sender account not found.", None
        if not receiver:
            return False, "Receiver mobile number is not registered on PakPay.", None
        if sender_mobile == receiver_mobile:
            return False, "Cannot transfer money to your own wallet.", None
        if receiver.is_frozen:
            return False, "Receiver wallet is currently frozen.", None

        receiver_label = f"{receiver.owner_name} ({receiver_mobile})"
        success, msg, tx = sender.debit_amount(amount, "Wallet Transfer", receiver_label, mpin)

        if success:
            sender_label = f"{sender.owner_name} ({sender_mobile})"
            receiver.receive_money(amount, sender_label)
            self.storage.save_accounts(self.accounts)

        return success, msg, tx

    def transfer_to_bank(self, sender_mobile, bank_name, account_no, amount, mpin):
        sender = self.accounts.get(sender_mobile)
        if not sender:
            return False, "Sender account not found.", None
        if bank_name not in self.SUPPORTED_BANKS:
            return False, "Selected bank is not supported.", None
        if len(account_no.strip()) < 10:
            return False, "Enter a valid bank account or IBAN number.", None

        receiver_label = f"{bank_name} - {account_no.strip()}"
        success, msg, tx = sender.debit_amount(amount, "Bank Transfer (IBFT)", receiver_label, mpin)

        if success:
            self.storage.save_accounts(self.accounts)

        return success, msg, tx
