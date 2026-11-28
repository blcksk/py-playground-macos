EXAMPLES = {
    "1. Functions & Return Values": {
        "description": (
            "Learn how functions work with parameters, print(), and return.\n"
            "Try running this code, then use the Function Tester below to call "
            "'greet' or 'add_numbers' with different inputs!"
        ),
        "code": '''def greet(name, greeting="Hello"):
    """Returns a friendly greeting message."""
    message = f"{greeting}, {name}!"
    print("Inside greet() -> printed:", message)
    return message


def add_numbers(a, b):
    """Adds two numbers and returns the result."""
    return a + b


# Run examples directly:
result1 = greet("Mac User")
result2 = add_numbers(10, 25)
print("Returned from add_numbers:", result2)
'''
    },
    "2. Variables & Data Types": {
        "description": "Explore strings, integers, floats, booleans, and checking types with type().",
        "code": '''name = "Python"       # str (text)
version = 3           # int (whole number)
pi = 3.14159          # float (decimal)
is_fun = True         # bool (True or False)

print(f"Language: {name} (type: {type(name).__name__})")
print(f"Version: {version} (type: {type(version).__name__})")
print(f"Pi: {pi} (type: {type(pi).__name__})")
print(f"Is fun? {is_fun} (type: {type(is_fun).__name__})")


def describe_value(value):
    """Returns the value and its Python data type."""
    return f"{repr(value)} is a {type(value).__name__}"
'''
    },
    "3. Conditionals (if / elif / else)": {
        "description": "Test decision-making logic using if, elif, and else statements.",
        "code": '''def check_temperature(celsius):
    """Classifies temperature in Celsius."""
    if celsius >= 30:
        return "Hot!"
    elif celsius >= 18:
        return "Pleasant"
    elif celsius >= 5:
        return "Chilly"
    else:
        return "Freezing!"


for temp in [32, 21, 10, -2]:
    print(f"{temp}°C -> {check_temperature(temp)}")
'''
    },
    "4. Lists & Loops": {
        "description": "Practice working with lists, for-loops, and list comprehensions.",
        "code": '''fruits = ["apple", "banana", "cherry"]
fruits.append("mango")

print("Looping through fruits:")
for index, fruit in enumerate(fruits, start=1):
    print(f"  {index}. {fruit.capitalize()}")


def filter_even_numbers(numbers):
    """Returns only the even numbers from a list."""
    return [n for n in numbers if n % 2 == 0]


sample = [1, 2, 3, 4, 5, 6, 7, 8]
print("Even numbers:", filter_even_numbers(sample))
'''
    },
    "5. Dictionaries": {
        "description": "Store and look up key-value pairs using Python dictionaries.",
        "code": '''student = {
    "name": "Alex",
    "age": 20,
    "skills": ["Python", "Git"]
}

student["skills"].append("macOS")
print("Student dictionary:", student)


def lookup_word(word):
    """Looks up a simple Python term."""
    glossary = {
        "list": "An ordered, changeable collection like [1, 2, 3]",
        "dict": "Key-value pairs like {'a': 1}",
        "def": "Keyword used to create a function",
    }
    return glossary.get(word.lower(), "Word not found in glossary.")


print("Meaning of 'def':", lookup_word("def"))
'''
    },
    "6. Error Handling (try / except)": {
        "description": "See how Python catches errors gracefully without crashing.",
        "code": '''def safe_divide(a, b):
    """Divides a by b and handles division by zero."""
    try:
        result = a / b
        return result
    except ZeroDivisionError:
        return "Error: You cannot divide by zero!"
    except TypeError:
        return "Error: Please provide numbers only."


print("10 / 2 =", safe_divide(10, 2))
print("10 / 0 =", safe_divide(10, 0))
print("10 / 'a' =", safe_divide(10, "a"))
'''
    },
}
