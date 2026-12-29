
word = "Acknowledgement!"
print(word[0])
print(word[0:3])
print(word[:3])
print(word[3:])
print(word[-2:])

print(word.split("e"))
print(word.split("e", 1))
print(word.count("e"))

print(f"Formatting using f-string: {word}")

price = 1234.56
print(f"Price: ${price:.2f}")
print(f"Price: ${price:,.2f}")
print(f"Price: ${price:,.0f}")
print(f"Percenttage: {price:.2%}")

print(chr(65))
print(ord("A"))


raw = "  ada LOVELACE ; Ada.Lovelace@Example.COM ;  london "
print(f"Name: {raw.strip().split(';')[0].strip().title()}")
print(f"Email: {raw.strip().split(';')[1].strip().lower()}")
print(f"Domain: {raw.strip().split(';')[1].strip().split('@')[1].lower()}")
print(f"City: {raw.strip().split(';')[2].strip().title()}") 

lines = ["Notebook|3|4.5", "Mechanical pencil|2|12", "Laptop|1|1249.99"]
print("--------------------------------------------------")
print(f"{'Item':<25}{'Qty':>5}{'Price':>10}{'Total':>10}")
print("--------------------------------------------------")

for line in lines:
    item, qty, price = line.split("|")
    total = float(qty) * float(price)
    print(f"{item:<25}{qty:>5}{price:>10}{total:>10.2f}")

print("--------------------------------------------------")
lns = [line.split("|") for line in lines]
print(f"{lns[0][0]:<25}{lns[0][1]:>5}{lns[0][2]:>10}{(float(lns[0][1]) * float(lns[0][2])):>10}")
print(f"{lns[1][0]:<25}{lns[1][1]:>5}{lns[1][2]:>10}{(float(lns[1][1]) * float(lns[1][2])):>10}")
print(f"{lns[2][0]:<25}{lns[2][1]:>5}{lns[2][2]:>10}{(float(lns[2][1]) * float(lns[2][2])):>10}")
print("--------------------------------------------------")


rowlines = [
    b"2026-12-27T10:15:02 ERROR [payments] Card declined for ada@example.com",
    b"2026-12-27T10:15:09 INFO [auth] Login ok: zo\xc3\xab@example.com",
    b"2026-12-27T10:16:44 WARNING [payments] Slow reply \xff 2350ms",
    b"broken line",
]

def print_log_lines(rowlines: list[bytes]):
    print("from method: print_log_lines")
    print("----------------------------------------------------------------------------")
    print(f"{'Date':<15}{'Level':<12}{'Module':<12}{'Message':<50}")
    print("----------------------------------------------------------------------------")
    for line in rowlines:
        rtext = line.decode("utf-8", errors="replace")
        parts  = rtext.split("[")
        if len(parts) < 2:
            print(f"* Skipped: {parts[0]}")
            continue
        firstPart = parts[0].split(" ")
        secondPart = parts[1].split("]")
        print(f"{firstPart[0].strip()[0:10]:<15}{firstPart[1].strip().upper():<12}{secondPart[0].strip():<12}{secondPart[1].strip():<50}")
    print("----------------------------------------------------------------------------")

print_log_lines(rowlines)




