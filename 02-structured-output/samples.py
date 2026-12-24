from triage import triage

# Five test messages: easy, angry, vague, two problems, not English.
SAMPLES = [
    ("easy", "Where is my order #1002? It was due yesterday."),
    ("angry", "THIS IS THE THIRD TIME your app crashes at checkout!!! Useless!"),
    ("vague", "Hi, something is wrong. Please help."),
    ("two problems", "I can't log in to my account, and my last order arrived broken."),
    ("not English", "Mi pedido llegó incompleto, faltan dos productos."),
]

# Triage each one and print one line per result.
for name, message in SAMPLES:
    result = triage(message)
    print(f"[{name}] {result.category} | {result.urgency} | {result.summary}")
