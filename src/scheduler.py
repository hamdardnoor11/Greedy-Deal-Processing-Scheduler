import heapq

from deal import Deal, parse_date


class DealScheduler:
    def __init__(self):
        self.funding_queue = []
        self.registration_queue = []
        self.deals = {}

    def add_deal(self, deal):
        """Add a deal to the correct queue based on funding status."""
        self.deals[deal.last_six_vin] = deal

        if deal.funds_transferred:
            deal.status = "Funded"
            heapq.heappush(
                self.registration_queue,
                (deal.agreement_signed_date, deal.last_six_vin, deal),
            )
        else:
            deal.status = "Waiting for Funding"
            heapq.heappush(
                self.funding_queue,
                (deal.estimated_funding_date, deal.last_six_vin, deal),
            )

    def view_funding_queue(self):
        """Return unfunded deals sorted by earliest estimated funding date."""
        return [item[2] for item in sorted(self.funding_queue)]

    def view_registration_queue(self):
        """Return funded deals sorted by oldest agreement signed date."""
        return [item[2] for item in sorted(self.registration_queue)]

    def mark_funded(self, last_six_vin):
        """Move a deal from funding queue to registration queue."""
        deal = self.deals.get(last_six_vin)

        if deal is None or deal.status == "Failed Funding":
            return False

        self._remove_from_funding_queue(last_six_vin)
        deal.funds_transferred = True
        deal.status = "Funded"

        heapq.heappush(
            self.registration_queue,
            (deal.agreement_signed_date, deal.last_six_vin, deal),
        )
        return True

    def delay_funding(self, last_six_vin, new_estimated_date):
        """Change the funding date and rebuild the funding queue."""
        deal = self.deals.get(last_six_vin)

        if deal is None or deal.funds_transferred or deal.status == "Failed Funding":
            return False

        if isinstance(new_estimated_date, str):
            new_estimated_date = parse_date(new_estimated_date)

        deal.estimated_funding_date = new_estimated_date
        self._remove_from_funding_queue(last_six_vin)
        heapq.heappush(
            self.funding_queue,
            (deal.estimated_funding_date, deal.last_six_vin, deal),
        )
        return True

    def mark_failed(self, last_six_vin):
        """Mark a deal as failed and remove it from active queues."""
        deal = self.deals.get(last_six_vin)

        if deal is None:
            return False

        self._remove_from_funding_queue(last_six_vin)
        self._remove_from_registration_queue(last_six_vin)
        deal.funds_transferred = False
        deal.status = "Failed Funding"
        return True

    def register_next_deal(self):
        """Register the oldest signed funded deal."""
        if not self.registration_queue:
            return None

        unused_date, unused_vin, deal = heapq.heappop(self.registration_queue)
        deal.status = "Registered"
        return deal

    def register_deal_by_vin(self, last_six_vin):
        """Register a specific funded deal by VIN."""
        deal = self.deals.get(last_six_vin)

        if deal is None or deal.status != "Funded":
            return None

        for unused_date, vin, queue_deal in self.registration_queue:
            if vin == last_six_vin:
                self._remove_from_registration_queue(last_six_vin)
                queue_deal.status = "Registered"
                return queue_deal

        return None

    def _remove_from_funding_queue(self, last_six_vin):
        self.funding_queue = [
            item for item in self.funding_queue if item[1] != last_six_vin
        ]
        heapq.heapify(self.funding_queue)

    def _remove_from_registration_queue(self, last_six_vin):
        self.registration_queue = [
            item for item in self.registration_queue if item[1] != last_six_vin
        ]
        heapq.heapify(self.registration_queue)
