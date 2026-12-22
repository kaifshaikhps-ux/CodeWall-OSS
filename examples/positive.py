def positive_sum(numbers):
    amount = 0
    for number in numbers:
        if number > 0:
            amount += number
    return amount
