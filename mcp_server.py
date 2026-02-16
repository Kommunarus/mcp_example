import sqlite3
# from contextlib import contextmanager
# from typing import List, Dict, Any, Optional
from fastmcp import FastMCP

# Инициализация MCP сервера
mcp = FastMCP('Employee Management System')

# Контекстный менеджер для работы с БД
conn = sqlite3.connect('dbs/my_db.db')
cursor = conn.cursor()


#### ИНСТРУМЕНТЫ ####
# Создать сотрудника
@mcp.tool()
def create_employee(name, position, salary, age):
    '''Создать нового сотрудника в базе данных'''
    employee = conn.execute(
        'INSERT INTO employees (name, position, salary, age) VALUES (?, ?, ?, ?)',
        (name, position, salary, age)
    )
    conn.commit()

    employee_id = employee.lastrowid

    return f'Сотрудник успешно создан. id: {employee_id}'


# Получить информацию о сотруднике
@mcp.tool()
def get_employee(employee_id):
    '''Получить информацию о сотруднике по ID'''
    employee = conn.execute(
        'SELECT * FROM employees WHERE id = ?',
        (employee_id,)
    ).fetchone()

    return employee

# Получить информацию о всех сотрудников
@mcp.tool()
def get_all_employee():
    '''Получить список всех сотрудников.'''
    employee = conn.execute(
        'SELECT * FROM employees'
    ).fetchall()

    return employee


# Обновиление зарплаты сотрудника
@mcp.tool()
def update_salary(employee_id, salary):
    '''Обновить зараплату сотруднику'''
    cursor.execute(
        f'UPDATE employees SET salary = ? WHERE id = ?',
        (salary, employee_id)
    )
    conn.commit()

    return 'Данные сотрудника успешно обновлены'


# Удалить сотрудника
@mcp.tool()
def delete_employee(employee_id):
    '''Удалить сотрудника по ID'''
    conn.execute('DELETE FROM employees WHERE id = ?', (employee_id,))
    conn.commit()
    return f'Сотрудник с ID {employee_id} успешно удален'


if __name__ == '__main__':
    # Запуск сервера
    mcp.run(transport="http", host="0.0.0.0", port=9000)