import allure


@allure.title("Проверка суммы")
@allure.tag("smoke")
@allure.label("owner", "qa")
def test_sum():
    """Демонстрационный тест, удовлетворяющий линтеру."""
    # Arrange
    left = 2
    right = 3

    # Act
    result = left + right

    # Assert
    with allure.step("Expected: сумма вычислена корректно"):
        assert result == 5
