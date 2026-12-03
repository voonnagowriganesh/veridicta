"""Synthetic trusted targets for reproducing the example reports."""


def leave_correct(requested_days, balance_days):
    if min(requested_days, balance_days) < 0:
        return "invalid"
    return "deny" if requested_days > balance_days else "approve"


def leave_defect(requested_days, balance_days):
    if min(requested_days, balance_days) < 0:
        return "invalid"
    return "approve"


def discount_correct(subtotal_cents, vip):
    if subtotal_cents < 0:
        return -1
    if subtotal_cents >= 10000:
        return 20 if vip else 10
    return 0


def discount_defect(subtotal_cents, vip):
    if subtotal_cents < 0:
        return -1
    if subtotal_cents > 10000:
        return 20 if vip else 10
    return 0
