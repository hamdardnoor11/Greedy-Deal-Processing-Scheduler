import os
import sys
import unittest


CURRENT_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(os.path.dirname(CURRENT_DIR), "src")
sys.path.insert(0, SRC_DIR)

from deal import Deal, parse_date
from scheduler import DealScheduler


class TestDealScheduler(unittest.TestCase):
    def setUp(self):
        self.scheduler = DealScheduler()

    def test_unfunded_deals_go_to_funding_queue(self):
        deal = Deal("111111", "04/01/2026", "04/10/2026", "Finance", False)

        self.scheduler.add_deal(deal)

        self.assertEqual(len(self.scheduler.view_funding_queue()), 1)
        self.assertEqual(len(self.scheduler.view_registration_queue()), 0)

    def test_funded_deals_go_to_registration_queue(self):
        deal = Deal("222222", "04/01/2026", "04/10/2026", "Cash", True)

        self.scheduler.add_deal(deal)

        self.assertEqual(len(self.scheduler.view_funding_queue()), 0)
        self.assertEqual(len(self.scheduler.view_registration_queue()), 1)

    def test_funding_queue_sorts_by_earliest_estimated_funding_date(self):
        later_deal = Deal("333333", "04/01/2026", "04/15/2026", "Finance", False)
        earlier_deal = Deal("444444", "04/02/2026", "04/08/2026", "Cash", False)

        self.scheduler.add_deal(later_deal)
        self.scheduler.add_deal(earlier_deal)

        queue = self.scheduler.view_funding_queue()
        self.assertEqual(queue[0].last_six_vin, "444444")

    def test_registration_queue_sorts_by_oldest_agreement_signed_date(self):
        newer_deal = Deal("555555", "04/05/2026", "04/08/2026", "Finance", True)
        older_deal = Deal("666666", "04/01/2026", "04/08/2026", "Cash", True)

        self.scheduler.add_deal(newer_deal)
        self.scheduler.add_deal(older_deal)

        queue = self.scheduler.view_registration_queue()
        self.assertEqual(queue[0].last_six_vin, "666666")

    def test_marking_deal_as_funded_moves_it_to_registration_queue(self):
        deal = Deal("777777", "04/01/2026", "04/10/2026", "Finance", False)
        self.scheduler.add_deal(deal)

        updated = self.scheduler.mark_funded("777777")

        self.assertTrue(updated)
        self.assertEqual(len(self.scheduler.view_funding_queue()), 0)
        self.assertEqual(len(self.scheduler.view_registration_queue()), 1)
        self.assertEqual(deal.status, "Funded")

    def test_delayed_funding_updates_date_and_reorders_queue(self):
        first_deal = Deal("888888", "04/01/2026", "04/06/2026", "Finance", False)
        second_deal = Deal("999999", "04/01/2026", "04/10/2026", "Cash", False)
        self.scheduler.add_deal(first_deal)
        self.scheduler.add_deal(second_deal)

        updated = self.scheduler.delay_funding("888888", "04/20/2026")

        queue = self.scheduler.view_funding_queue()
        self.assertTrue(updated)
        self.assertEqual(queue[0].last_six_vin, "999999")

    def test_bounced_funding_marks_failed_and_prevents_registration(self):
        deal = Deal("123456", "04/01/2026", "04/10/2026", "Personal Check", False)
        self.scheduler.add_deal(deal)

        failed = self.scheduler.mark_failed("123456")
        moved = self.scheduler.mark_funded("123456")

        self.assertTrue(failed)
        self.assertFalse(moved)
        self.assertEqual(deal.status, "Failed Funding")
        self.assertEqual(len(self.scheduler.view_registration_queue()), 0)

    def test_date_parser_accepts_dates_without_slashes(self):
        date_value = parse_date("06032026")

        self.assertEqual(date_value.month, 6)
        self.assertEqual(date_value.day, 3)
        self.assertEqual(date_value.year, 2026)

    def test_register_deal_by_vin_removes_it_from_registration_queue(self):
        first_deal = Deal("111111", "04/01/2026", "04/10/2026", "Cash", True)
        second_deal = Deal("222222", "04/02/2026", "04/10/2026", "Finance", True)
        self.scheduler.add_deal(first_deal)
        self.scheduler.add_deal(second_deal)

        registered = self.scheduler.register_deal_by_vin("222222")
        queue = self.scheduler.view_registration_queue()

        self.assertEqual(registered.last_six_vin, "222222")
        self.assertEqual(registered.status, "Registered")
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0].last_six_vin, "111111")


if __name__ == "__main__":
    unittest.main(verbosity=2)
