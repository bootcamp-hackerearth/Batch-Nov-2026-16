import pytest
import cli_storage

@pytest.fixture
def sample_data() -> list[dict[str, str]]:
    return [
        {"name": "Arun", "role": "Developer"},
        {"name": "Rahul", "role": "Tester"}
    ]

def test_add_record(monkeypatch: pytest.MonkeyPatch) -> None:
    inputs = iter(["Ashwin", "Developer"])

    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    data: list[dict[str, str]] = []

    result = cli_storage.add_record(data)

    assert result == [
        {"name": "Ashwin", "role": "Developer"}
    ]

def test_display_data(
    sample_data: list[dict[str, str]],
    capsys: pytest.CaptureFixture[str]
) -> None:
    cli_storage.display_data(sample_data)

    captured = capsys.readouterr()

    assert "Arun" in captured.out
    assert "Rahul" in captured.out
    assert "Developer" in captured.out

def test_save_and_load_data(
    sample_data: list[dict[str, str]],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pytest.TempPathFactory
) -> None:
    file_path = tmp_path / "data.json"

    monkeypatch.setattr(cli_storage, "FILE_PATH", file_path)

    cli_storage.save_data(sample_data)

    result = cli_storage.load_data()

    assert result == sample_data

@pytest.mark.parametrize(
    "choice, expected",
    [
        ("3", "Exiting application."),
        ("4", "Invalid choice.")
    ]
)
def test_cli_menu(
    choice: str,
    expected: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: pytest.TempPathFactory,
    capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        cli_storage,
        "FILE_PATH",
        tmp_path / "data.json"
    )
    monkeypatch.setattr("builtins.input", lambda _: choice)
    cli_storage.main()
    captured = capsys.readouterr()
    assert expected in captured.out

def test_invalid_deposit() -> None:
    account = cli_storage.BankAccount(1000)

    with pytest.raises(cli_storage.InvalidAmountError):
        account.deposit(-100)

def test_invalid_withdrawal() -> None:
    account = cli_storage.BankAccount(1000)

    with pytest.raises(cli_storage.InvalidAmountError):
        account.withdraw(0)

def test_insufficient_funds() -> None:
    account = cli_storage.BankAccount(1000)

    with pytest.raises(cli_storage.InsufficientFundsError):
        account.withdraw(1500)