

import sys
import ast
from functools import partial
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QGridLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)


def sumar(a, b):
    return a + b

def restar(a, b):
    return a - b

def multiplicar(a, b):
    return a * b

def dividir(a, b):
    if b == 0:
        raise ZeroDivisionError("Division entre cero")
    return a / b



OPERACIONES = {
    ast.Add: sumar,
    ast.Sub: restar,
    ast.Mult: multiplicar,
    ast.Div: dividir,
}

def evaluar_nodo(nodo):

    if isinstance(nodo, ast.BinOp): 
        izquierda = evaluar_nodo(nodo.left)
        derecha = evaluar_nodo(nodo.right)
        operacion = OPERACIONES[type(nodo.op)]
        return operacion(izquierda, derecha)
    elif isinstance(nodo, ast.Num):  
        return nodo.n
    elif isinstance(nodo, ast.Constant):  
        return nodo.value
    else:
        raise ValueError("Expresion no soportada")

def evaluateExpression(expression):
    
    try:
        nodo = ast.parse(expression, mode="eval").body
        return str(evaluar_nodo(nodo))
    except ZeroDivisionError:
        return 
    except Exception:
        return "ERROR"



ERROR_MSG = "ERROR"
WINDOW_SIZE = 250
DISPLAY_HEIGHT = 40
BUTTON_SIZE = 45

class PyCalcWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyCalc")
        self.setFixedSize(WINDOW_SIZE, WINDOW_SIZE)

       
        self.generalLayout = QVBoxLayout()
        self._centralWidget = QWidget(self)
        self.setCentralWidget(self._centralWidget)
        self._centralWidget.setLayout(self.generalLayout)

        
        self._createDisplay()
        self._createButtons()

    def _createDisplay(self):
        self.display = QLineEdit()
        self.display.setFixedSize(WINDOW_SIZE - 20, DISPLAY_HEIGHT)
        self.display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.display.setReadOnly(True)
        self.generalLayout.addWidget(self.display)

    def _createButtons(self):
        self.buttonMap = {}
        buttonsLayout = QGridLayout()

        
        keyBoard = [
            ["7", "8", "9", "/", "C"],
            ["4", "5", "6", "*", "("],
            ["1", "2", "3", "-", ")"],
            ["0", "00", ".", "+", "="],
        ]

        for row, keys in enumerate(keyBoard):
            for col, key in enumerate(keys):
                self.buttonMap[key] = QPushButton(key)
                self.buttonMap[key].setFixedSize(BUTTON_SIZE, BUTTON_SIZE)
                buttonsLayout.addWidget(self.buttonMap[key], row, col)

        self.generalLayout.addLayout(buttonsLayout)

    
    def setDisplayText(self, text):
        self.display.setText(text)
        self.display.setFocus()

    def displayText(self):
        return self.display.text()

    def clearDisplay(self):
        self.setDisplayText("")


class PyCalc:
    def __init__(self, model, view):
        self._evaluate = model
        self._view = view
        self._connectSignalsAndSlots()

    def _calculateResult(self):
        result = self._evaluate(expression=self._view.displayText())
        self._view.setDisplayText(result)

    def _buildExpression(self, subExpression):
        if self._view.displayText() in {ERROR_MSG, "ERROR (division por 0)"}:
            self._view.clearDisplay()
        expression = self._view.displayText() + subExpression
        self._view.setDisplayText(expression)

    def _connectSignalsAndSlots(self):
        for keySymbol, button in self._view.buttonMap.items():
            if keySymbol not in {"=", "C"}:
                button.clicked.connect(
                    partial(self._buildExpression, keySymbol)
                )

        self._view.buttonMap["="].clicked.connect(self._calculateResult)
        self._view.display.returnPressed.connect(self._calculateResult)
        self._view.buttonMap["C"].clicked.connect(self._view.clearDisplay)



def main():
    pycalc = QApplication(sys.argv)
    view = PyCalcWindow()
    view.show()
    model = evaluateExpression
    PyCalc(model=model, view=view)
    sys.exit(pycalc.exec())

if __name__ == "__main__":
    main()