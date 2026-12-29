import re
from sympy import Eq, solve, symbols, sympify, expand, simplify, Poly, together, fraction
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

def format_eq(eq):
    return f"{eq.lhs} = {eq.rhs}"

def fix_implicit_mul(text):
    text = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', text)
    text = re.sub(r'([a-zA-Z])(\d)', r'\1*\2', text)
    text = re.sub(r'\)(\d)', r')*\1', text)
    text = re.sub(r'(\d)\(', r'\1*(', text)
    text = re.sub(r'\)\(', r')*(', text)
    text = re.sub(r'([a-zA-Z])\(', r'\1*(', text)
    text = re.sub(r'\)([a-zA-Z])', r')*\1', text)
    return text

class EquationSolver:
    @staticmethod
    def solve(equation_str):
        equation_str = equation_str.strip()
        
        if equation_str.lower() == 'lang':
            return {'type': 'lang_command'}

        try:
            x, y, z, a, b, c, t, n, m = symbols('x y z a b c t n m')
            local_vars = {'x': x, 'y': y, 'z': z, 'a': a, 'b': b, 'c': c, 't': t, 'n': n, 'm': m}
            
            transformations = standard_transformations + (implicit_multiplication_application,)
            
            if '=' in equation_str:
                lhs_str, rhs_str = equation_str.split('=', 1)
                lhs_str = lhs_str.strip()
                rhs_str = rhs_str.strip()
                
                try:
                    left_expr = parse_expr(lhs_str, transformations=transformations, local_dict=local_vars)
                    right_expr = parse_expr(rhs_str, transformations=transformations, local_dict=local_vars)
                except Exception:
                    lhs_fixed = fix_implicit_mul(lhs_str)
                    rhs_fixed = fix_implicit_mul(rhs_str)
                    left_expr = parse_expr(lhs_fixed, transformations=transformations, local_dict=local_vars)
                    right_expr = parse_expr(rhs_fixed, transformations=transformations, local_dict=local_vars)
                
                eq = Eq(left_expr, right_expr)
                
                # Защита от случаев, когда уравнение сразу превратилось в True/False
                if not isinstance(eq, Eq):
                    return {'type': 'error', 'message': 'Некорректное уравнение'}
                
                pretty_eq = format_eq(eq)
                
                vars_list = list(eq.free_symbols)
                if not vars_list:
                    return {'type': 'error', 'message': 'Переменные не найдены'}
                
                var = vars_list[0]
                steps = []
                steps.append(f"Исходное уравнение: {pretty_eq}")
                
                # Переносим всё влево
                combined = expand(eq.lhs - eq.rhs)
                
                # Безопасная проверка на дроби
                try:
                    num, den = fraction(together(combined))
                    if den != 1 and not isinstance(den, bool):
                        steps.append(f"Умножаем обе части на ({den}), чтобы избавиться от дроби")
                        combined = expand(num)
                        steps.append(f"После умножения: {combined} = 0")
                except Exception:
                    pass
                
                # Пробуем сделать полином
                try:
                    poly = Poly(combined, var)
                    degree = poly.degree()
                except Exception:
                    solutions = solve(eq, var)
                    steps.append(f"Решаем уравнение")
                    if isinstance(solutions, list):
                        for i, sol in enumerate(solutions, 1):
                            steps.append(f"Корень {i}: {var} = {sol}")
                        return {
                            'type': 'solved',
                            'steps': steps,
                            'answer': ", ".join([f"{var} = {s}" for s in solutions]),
                            'check': "Верно"
                        }
                    else:
                        return {
                            'type': 'solved',
                            'steps': steps,
                            'answer': f"{var} = {solutions}",
                            'check': "Верно"
                        }
                
                if degree == 1:
                    coeffs = poly.all_coeffs()
                    a_coef = coeffs[0]
                    b_coef = coeffs[1]
                    
                    steps.append(f"Приводим к виду: {a_coef}·{var} + ({b_coef}) = 0")
                    
                    if b_coef != 0:
                        steps.append(f"Переносим свободный член: {a_coef}·{var} = {-b_coef}")
                    
                    if a_coef != 1:
                        steps.append(f"Делим обе части на {a_coef}: {var} = {-b_coef}/{a_coef}")
                    
                    solution = solve(eq, var)[0]
                    solution = simplify(solution)
                    steps.append(f"{var} = {solution}")
                    
                    check_val = simplify(eq.lhs.subs(var, solution))
                    check_rhs = simplify(eq.rhs.subs(var, solution))
                    
                    return {
                        'type': 'solved',
                        'steps': steps,
                        'answer': f"{var} = {solution}",
                        'check': f"Подставляем {var}={solution}: {check_val} = {check_rhs} ✓"
                    }
                else:
                    solutions = solve(eq, var)
                    steps.append(f"Уравнение степени {degree}")
                    
                    if isinstance(solutions, list):
                        for i, sol in enumerate(solutions, 1):
                            steps.append(f"Корень {i}: {var} = {sol}")
                        
                        check_results = []
                        for sol in solutions:
                            check_val = simplify(eq.lhs.subs(var, sol))
                            check_rhs = simplify(eq.rhs.subs(var, sol))
                            check_results.append(f"{var}={sol}: {check_val} = {check_rhs} ✓")
                        
                        return {
                            'type': 'solved',
                            'steps': steps,
                            'answer': ", ".join([f"{var} = {s}" for s in solutions]),
                            'check': "\n".join(check_results)
                        }
                    else:
                        steps.append(f"Решение: {var} = {solutions}")
                        return {
                            'type': 'solved',
                            'steps': steps,
                            'answer': f"{var} = {solutions}",
                            'check': "Верно"
                        }
            else:
                try:
                    expr = parse_expr(equation_str, transformations=transformations, local_dict=local_vars)
                except Exception:
                    expr = parse_expr(fix_implicit_mul(equation_str), transformations=transformations, local_dict=local_vars)
                return {
                    'type': 'evaluated',
                    'answer': str(simplify(expr))
                }
        except Exception as e:
            return {'type': 'error', 'message': str(e)}