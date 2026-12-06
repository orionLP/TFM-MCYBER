"""
Module defining the different operators that we can use in a c program
"""

import enum
import dataclasses

@dataclasses.dataclass
class Operator():
    """
    Represents an operator

    @ivar pycparser_string: The string that pycparser associates this operator with
    """
    
    pycparser_string: str

class AssignmentCOperator(enum.Enum):
    """
    Lists different assignment operators
    """
    
    ASSIGNMENT = Operator('=')
    ADDITIVEASSIGNMENT = Operator('+=')

class UnaryCOperator(enum.Enum):
    """
    Lists different unary operators
    """
    
    ADDRESS = Operator('&')
    DEREFERENCE = Operator('*')
    NOT = Operator('!')

class BinaryCOperator(enum.Enum):
    """
    Lists different binary operators
    """
    
    ADDITION = Operator('+')
    SUBTRACTION = Operator('-')
    DIVISION = Operator('/')
    MULTIPLICATION = Operator('*')
    MODULO = Operator('%')
    EQUAL = Operator('==')
    NOTEQUAL = Operator('!=')
    LESS = Operator('<')
    LESSOREQUAL = Operator('<=')
    OR = Operator('||')
    BITWISEOR = Operator('|')
    AND = Operator('&&')
    BITWISEAND = Operator('&')
