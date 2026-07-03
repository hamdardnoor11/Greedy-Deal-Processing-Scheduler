from dataclasses import dataclass
from datetime import datetime


DATE_FORMAT = "%m/%d/%Y"
DATE_FORMAT_NO_SLASHES = "%m%d%Y"


def parse_date(date_text):
    """Convert date text into a date object."""
    date_text = date_text.strip()

    for date_format in (DATE_FORMAT, DATE_FORMAT_NO_SLASHES):
        try:
            return datetime.strptime(date_text, date_format).date()
        except ValueError:
            pass

    raise ValueError("Date must be MM/DD/YYYY or MMDDYYYY.")


@dataclass
class Deal:
    last_six_vin: str
    agreement_signed_date: object
    estimated_funding_date: object
    funding_type: str
    funds_transferred: bool = False
    status: str = "Waiting for Funding"

    def __post_init__(self):
        if isinstance(self.agreement_signed_date, str):
            self.agreement_signed_date = parse_date(self.agreement_signed_date)

        if isinstance(self.estimated_funding_date, str):
            self.estimated_funding_date = parse_date(self.estimated_funding_date)

        self.last_six_vin = self.last_six_vin.strip()

        if self.funds_transferred and self.status == "Waiting for Funding":
            self.status = "Funded"

    def __str__(self):
        signed = self.agreement_signed_date.strftime(DATE_FORMAT)
        funding = self.estimated_funding_date.strftime(DATE_FORMAT)
        transferred = "Yes" if self.funds_transferred else "No"

        return (
            f"VIN: {self.last_six_vin} | Signed: {signed} | "
            f"Est. Funding: {funding} | Type: {self.funding_type} | "
            f"Funds Transferred: {transferred} | Status: {self.status}"
        )
