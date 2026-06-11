import sys
from calculator import Calculator


def repl():
    calc = Calculator()
    print("Scientific Calculator — type 'help' for commands, 'exit' to quit")
    while True:
        try:
            s = input('> ').strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not s:
            continue
        cmd = s.lower()
        if cmd in ("exit", "quit"):
            break
        if cmd == "help":
            print("Commands: help, mode <RAD|DEG|GRAD>, mem store <k>, mem recall <k>, history, clear, quad, solve, save, load, exit")
            print("Enter mathematical expressions using sin(), cos(), log(), etc. Use ans for last answer.")
            print("Examples: sin(pi/2), 2^8, 50%, fact(5), comb(5,2)")
            continue
        if cmd.startswith('mode'):
            parts = cmd.split()
            if len(parts) == 2:
                try:
                    calc.set_mode(parts[1])
                    print('Mode set to', calc.mode)
                except Exception as e:
                    print('Error:', e)
            else:
                print('Usage: mode RAD|DEG|GRAD')
            continue
        if cmd.startswith('mem'):
            parts = s.split()
            if len(parts) >= 3 and parts[1] == 'store':
                key = parts[2]
                try:
                    val = calc.last
                    calc.store_memory(key, val)
                    print(f'stored {val} in {key}')
                except Exception as e:
                    print('Error:', e)
            elif len(parts) >= 3 and parts[1] == 'recall':
                key = parts[2]
                print(calc.recall_memory(key))
            else:
                print('Usage: mem store <key> | mem recall <key>')
            continue
        if cmd.startswith('quad'):
            parts = s.split()
            if len(parts) == 4:
                try:
                    a, b, c = map(float, parts[1:4])
                    roots = calc.quad(a, b, c)
                    print('roots:', roots)
                except Exception as e:
                    print('Error:', e)
            else:
                print('Usage: quad <a> <b> <c>')
            continue
        if cmd.startswith('solve'):
            # simple linear solver for 2x2 with inline lists: solve [[a,b],[c,d]] [e,f]
            try:
                parts = s.split(None, 1)
                if len(parts) == 2:
                    expr = parts[1]
                    # expect two python literals separated by space
                    a_str, b_str = expr.split(None, 1)
                    A = eval(a_str)
                    B = eval(b_str)
                    sol = calc.solve_system(A, B)
                    print('solution:', sol)
                else:
                    print('Usage: solve <A> <B>   (e.g. solve [[1,2],[3,4]] [5,6])')
            except Exception as e:
                print('Error:', e)
            continue
        if cmd.startswith('save'):
            parts = s.split()
            path = parts[1] if len(parts) > 1 else None
            try:
                calc.save_state(path)
                print('state saved to', path or calc.state_file)
            except Exception as e:
                print('Error:', e)
            continue
        if cmd.startswith('load'):
            parts = s.split()
            path = parts[1] if len(parts) > 1 else None
            try:
                calc.load_state(path)
                print('state loaded from', path or calc.state_file)
            except Exception as e:
                print('Error:', e)
            continue
        if cmd == 'history':
            for e, v in calc.history:
                print(e, '=>', v)
            continue
        if cmd == 'clear':
            calc.history.clear()
            print('history cleared')
            continue
        try:
            result = calc.evaluate(s)
            print(result)
        except Exception as e:
            print('Error:', e)


if __name__ == '__main__':
    repl()
