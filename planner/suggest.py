
from datetime import timedelta


def _previous_weekdays(date):
    """Return the same weekday from the previous four weeks."""
    return [date - timedelta(weeks=week) for week in range(1, 5)]


def suggest(org, dish, date):
    """Suggest preparation quantity based on historical weekday sales.

    Consider the same weekday in the previous four weeks.
    Skip closed days and missing sales entries.
    Include explicitly recorded zero-sales days.
    Round up the average to the nearest whole portion.
    Return None if no matching sales history exists.
    """
    # TODO: Retrieve historical sales for the previous weekdays.
    # TODO: Filter valid sales records.
    # TODO: Calculate the suggested quantity.

    raise NotImplementedError
