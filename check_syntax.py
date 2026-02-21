import ast

try:
    with open('dashboard.py', encoding='utf-8') as f:
        ast.parse(f.read())
    print('✅ Dashboard.py syntax is valid')
except SyntaxError as e:
    print(f'❌ Syntax error in dashboard.py: {e}')

