from __future__ import annotations

from collections import UserDict
from typing import Callable, List, Tuple
import logging


class Field:
    def __init__(self, value: str) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    def __init__(self, value: str) -> None:
        value = value.strip()
        if not value:
            raise ValueError("Name is required.")
        super().__init__(value)


class Phone(Field):
    def __init__(self, value: str) -> None:
        value = value.strip()
        if not (value.isdigit() and len(value) == 10):
            raise ValueError("Phone must contain exactly 10 digits.")
        super().__init__(value)


class Record:
    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones: list[Phone] = []

    def add_phone(self, phone: str) -> None:
        new_phone = Phone(phone)
        self.phones.append(new_phone)

    def remove_phone(self, phone: str) -> None:
        existing = self.find_phone(phone)
        if existing is None:
            raise ValueError("Phone not found.")
        self.phones.remove(existing)

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        existing = self.find_phone(old_phone)
        if existing is None:
            raise ValueError("Phone not found.")
        existing.value = Phone(new_phone).value

    def find_phone(self, phone: str) -> Phone | None:
        phone = phone.strip()
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def __str__(self) -> str:
        phones_str = "; ".join(p.value for p in self.phones)
        return f"Contact name: {self.name.value}, phones: {phones_str}"


class AddressBook(UserDict):
    def add_record(self, record: Record) -> None:
        self.data[record.name.value] = record

    def find(self, name: str) -> Record:
        name = name.strip()
        if name not in self.data:
            raise KeyError
        return self.data[name]

    def delete(self, name: str) -> None:
        name = name.strip()
        if name not in self.data:
            raise KeyError
        del self.data[name]


def input_error(func: Callable) -> Callable:
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Enter the argument for the command."
        except KeyError:
            return "Contact not found."
        except Exception as e:
            logging.exception("Unexpected error occurred")
            return f"Unexpected error: {str(e)}"

    return inner


@input_error
def add_contact(args: List[str], book: AddressBook) -> str:
    name, phone = args

    record = book.data.get(name)
    if record is None:
        record = Record(name)
        book.add_record(record)

    record.add_phone(phone)
    return "Contact added."


@input_error
def change_contact(args: List[str], book: AddressBook) -> str:
    name, old_phone, new_phone = args
    record = book.find(name)

    record.edit_phone(old_phone, new_phone)

    return "Contact updated."


@input_error
def show_phone(args: List[str], book: AddressBook) -> str:
    name = args[0]
    record = book.find(name)

    if not record.phones:
        return "No phones found."

    return "; ".join(p.value for p in record.phones)


@input_error
def show_all(_args: List[str], book: AddressBook) -> str:
    if not book.data:
        return "No contacts saved."

    return "\n".join(str(record) for record in book.data.values())


@input_error
def remove_phone(args: List[str], book: AddressBook) -> str:
    name, phone = args
    record = book.find(name)
    record.remove_phone(phone)
    return "Phone removed."


@input_error
def find_phone(args: List[str], book: AddressBook) -> str:
    name, phone = args
    record = book.find(name)
    found = record.find_phone(phone)
    if found is None:
        return "Phone not found."
    return found.value
    
@input_error
def find_contact(args: List[str], book: AddressBook) -> str:
    name = args[0]
    record = book.find(name)
    return str(record)


def say_hello() -> str:
    return "How can I help you?"


def parse_input(user_input: str) -> Tuple[str, List[str]]:
    parts = user_input.strip().split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]


def execute_command(command: str, args: List[str], book: AddressBook) -> str:
    commands = {
        "add": add_contact,    # add <name> <phone>
        "change": change_contact,  # change <name> <old_phone> <new_phone>
        "phone": show_phone,   # phone <name>
        "all": show_all,   # all
        "remove-phone": remove_phone, # remove-phone <name> <phone>
        "find-phone": find_phone,      # find-phone <name> <phone>
        "hello": lambda _args, _book: say_hello(),
    }

    handler = commands.get(command)
    if handler is None:
        return "Invalid command."

    return handler(args, book)


def main() -> None:
    book = AddressBook()

    print("Welcome to the assistant bot!")

    while True:
        try:
            user_input = input("Enter a command: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGood bye!")
            break

        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            print("Good bye!")
            break

        if command == "":
            print("Enter a command.")
            continue

        response = execute_command(command, args, book)
        print(response)



main()