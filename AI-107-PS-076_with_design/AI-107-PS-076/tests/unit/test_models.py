import unittest
from datetime import date
from decimal import Decimal

from ration_engine.core.enums import AuthMethod, CardType, Commodity, MemberStatus
from ration_engine.core.errors import InvalidQuantityError, ValidationError
from ration_engine.core.period import Month
from ration_engine.models import (
    DistrictAllocation, DistrictConfig, Member, RationCard, SaleItem, Shop, ShopCalendar, Transaction,
)


def member(mid="M1", seeded=True, **kw):
    return Member(mid, "C1", date(1990, 1, 1), seeded, date(2025, 1, 1), **kw)


class TestCard(unittest.TestCase):
    def test_seeded_member_detection(self):
        card = RationCard("C1", CardType.PHH, "D1", "S1")
        card.add_member(member("M1", seeded=False))
        self.assertFalse(card.has_seeded_member)
        card.add_member(member("M2", seeded=True))
        self.assertTrue(card.has_seeded_member)

    def test_deceased_seeded_member_does_not_count_as_seeded(self):
        card = RationCard("C1", CardType.PHH, "D1", "S1")
        card.add_member(member("M1", status=MemberStatus.DECEASED, status_changed_on=date(2025, 2, 3)))
        self.assertFalse(card.has_seeded_member)

    def test_rejects_bad_members(self):
        card = RationCard("C1", CardType.AAY, "D1", "S1")
        card.add_member(member("M1"))
        with self.assertRaises(ValidationError):
            card.add_member(member("M1"))            # duplicate
        with self.assertRaises(ValidationError):
            card.add_member(Member("M9", "OTHER", date(1990, 1, 1), True, date(2025, 1, 1)))
        with self.assertRaises(ValidationError):
            member("M3", status=MemberStatus.MIGRATED)   # no event date


class TestCommodityModels(unittest.TestCase):
    def test_district_split(self):
        d = DistrictConfig("D1", Decimal("70"))
        self.assertEqual(d.wheat_share_percent, Decimal("30"))
        with self.assertRaises(ValidationError):
            DistrictConfig("D1", Decimal("101"))
        with self.assertRaises(InvalidQuantityError):
            DistrictConfig("D1", 70.0)

    def test_allocation_whole_units_only(self):
        DistrictAllocation("D1", Month(2025, 1), Commodity.RICE, 3)
        with self.assertRaises(ValidationError):
            DistrictAllocation("D1", Month(2025, 1), Commodity.RICE, 2.5)


class TestShopAndTransaction(unittest.TestCase):
    def test_shop_capacity_must_be_decimal(self):
        Shop("S1", "D1", "Dealer", {Commodity.RICE: Decimal("5000")})
        with self.assertRaises(InvalidQuantityError):
            Shop("S1", "D1", "Dealer", {Commodity.RICE: 5000.0})

    def test_calendar_dates_must_be_in_month(self):
        with self.assertRaises(ValidationError):
            ShopCalendar("S1", Month(2025, 1), frozenset({date(2025, 2, 1)}))

    def test_sale_item_positive_decimal(self):
        SaleItem(Commodity.RICE, Decimal("2.5"))
        for bad in (Decimal("0"), Decimal("-1")):
            with self.assertRaises(ValidationError):
                SaleItem(Commodity.RICE, bad)

    def test_transaction_rules(self):
        item = SaleItem(Commodity.RICE, Decimal("2.5"))
        Transaction("T1", date(2025, 1, 5), "C1", "S1", (item,), fallback_method=AuthMethod.OTP)
        with self.assertRaises(ValidationError):
            Transaction("T2", date(2025, 1, 5), "C1", "S1", ())
        with self.assertRaises(ValidationError):
            Transaction("T3", date(2025, 1, 5), "C1", "S1", (item,), fallback_method=AuthMethod.BIOMETRIC)


if __name__ == "__main__":
    unittest.main()
