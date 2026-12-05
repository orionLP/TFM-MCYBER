"""
Module defining classes that help construct c code (ifs, whiles, etc)
"""

import abc
import pycparser
import copy

from src.lib.crypto.rng import prng

import networkx as nx
import src.lib.chandling.ctypes as ctypes
import src.lib.chandling.coperators as coperators
import src.lib.chandling.variableclassifier as variableclassifier
import src.lib.chandling.dependencyresolver as dependencyresolver
import src.lib.chandling.pycparserfinder as pycparserfinder
import src.lib.chandling.pycparsertypes as pycparsertypes
import src.lib.obfuscation.utils.namegenerator as namegenerator

class CBuilder(abc.ABC):
    """
    An abstract class defining the interface that classes for building simple c blocks will have
    """
    
    def __init__(self, integer_definitions: ctypes.CTypeTable) -> None:
        """
        Initialize an instance of a c bulider

        @param integer_definitions: A table defining the size of integer types
        """
        
        self._integer_definitions = integer_definitions
    
    @abc.abstractmethod
    def variable(self, variable_name: str) -> pycparser.c_ast.ID:
        """
        Create a variable given a name

        @param variable_name: The name to use of the variable
        @return: An object representing the variable
        """
        
        pass
    
    @abc.abstractmethod
    def constant(self, constant_type: ctypes.CTypes, value: int) -> pycparser.c_ast.Constant:
        """
        Create a constant given a type and value

        @param constant_type: The integer type to use
        @param value: The value of the constant
        @return: An object representing the constant
        """
        
        pass
    
    @abc.abstractmethod
    def unary_operation(self, operator: coperators.UnaryCOperator, operand: pycparser.c_ast.Node) -> pycparser.c_ast.Node:
        """
        Create an expression representing an unary operation

        @param operator: The operator to use
        @param operand: The object on which to perform the operation
        @return: An object representing the operation
        """
        
        pass
    
    @abc.abstractmethod
    def binary_operation(self, operator: coperators.BinaryCOperator, left_operand: pycparser.c_ast.Node, right_operand: pycparser.c_ast.Node) -> pycparser.c_ast.Node:
        """
        Create an expression representing a binary operation

        @param operator: The operator to use
        @param left_operand: The first operand to use in the operation
        @param right_operand: The second operand to use in the operation
        @return An object representing the operation
        """
        
        pass

    @abc.abstractmethod
    def block(self, items_list: list[pycparser.c_ast.Node]) -> pycparser.c_ast.Compound:
        """
        Create a block encapsulated by brackets

        @param items_list: The expressions in the block
        @return An object representing the block
        """
        
        pass

    @abc.abstractmethod
    def assignment(self, operator: coperators.AssignmentCOperator, left_value: pycparser.c_ast.Node, right_value: pycparser.c_ast.Node) -> pycparser.c_ast.Assignment:
        """
        Create an assignment

        @param operator: The assignment operator to use
        @param left_value: The lvalue to assign to
        @param right_value: The value to assign
        @return An object representing the assignment
        """
        
        pass
    
    @abc.abstractmethod
    def if_block(self, condition: pycparser.c_ast.Node, true_block: pycparser.c_ast.Compound, false_block: pycparser.c_ast.Compound | None = None) -> pycparser.c_ast.If:
        """
        Create an if block (with an optional else)

        @param condition: Expression to be evaluated by the if
        @param true_block: Block to execute if condition is true
        @param false_block: Block to execute if condition is false
        @return An object representing the if (else) block
        """
        
        pass
    
    @abc.abstractmethod
    def while_block(self, condition: pycparser.c_ast.Node, statement_block: pycparser.c_ast.Compound) -> pycparser.c_ast.While:
        """
        Create a while block

        @param condition: Expression to be evaluated by the while
        @param statement_block: Block to execute while condition is True
        @return An object representing the while block
        """
        
        pass
    
    @abc.abstractmethod
    def function_call(self, name: str, arguments: list[pycparser.c_ast.Node]) -> pycparser.c_ast.Node:
        """
        Create a function call

        @param name: The name of the function to call
        @param arguments: Arguments to use in the call
        @return An object representing the function call
        """
        
        pass

    @abc.abstractmethod
    def cast(self, target_type: ctypes.CTypes, expression: pycparser.c_ast.Node) -> pycparser.c_ast.Cast:
        """
        Create a cast to a specific type

        @param target_type: The type to cast to
        @param expression: The expression to cast
        @return Another expression casted to the asked type
        """
        
        pass

    @abc.abstractmethod
    def declaration(self, variable_name: str, integer_type: ctypes.CTypes, initializer: pycparser.c_ast.Node | None = None) -> pycparser.c_ast.Decl:
        """
        Create a variable declaration

        @param variable_name: Name of the variable to create
        @param integer_type: The integer type of the variable
        @param initalizer: What to initalize the variable to
        @return An object representing the declaration
        """
        
        pass

class StandardCBuilder(CBuilder):
    """
    Default builder to use to construct c code
    """
    
    def variable(self, variable_name: str) -> pycparser.c_ast.ID:
        return pycparser.c_ast.ID(
            name = variable_name
        )
    
    def constant(self, constant_type: ctypes.CTypes, value: int | str) -> pycparser.c_ast.Constant:
        const = pycparser.c_ast.Constant(
            type = self._integer_definitions[constant_type].cname_list,
            value = str(value)
        )

        return self.cast(
            constant_type,
            const
        )
    
    def unary_operation(self, operator: coperators.UnaryCOperator, operand: pycparser.c_ast.Node) -> pycparser.c_ast.Node:
        return pycparser.c_ast.UnaryOp(
            op = operator.value.pycparser_string,
            expr = copy.deepcopy(operand)
        )
    
    def binary_operation(self, operator: coperators.BinaryCOperator, left_operand: pycparser.c_ast.Node, right_operand: pycparser.c_ast.Node) -> pycparser.c_ast.Node:
        return pycparser.c_ast.BinaryOp(
            op = operator.value.pycparser_string,
            left = copy.deepcopy(left_operand),
            right = copy.deepcopy(right_operand)
        )

    def block(self, items_list: list[pycparser.c_ast.Node]) -> pycparser.c_ast.Compound:
        return pycparser.c_ast.Compound(
            block_items = copy.deepcopy(items_list)
        )
    
    def assignment(self, operator: coperators.AssignmentCOperator, left_value: pycparser.c_ast.Node, right_value: pycparser.c_ast.Node) -> pycparser.c_ast.Assignment:
        return pycparser.c_ast.Assignment(
            op = operator.value.pycparser_string,
            lvalue = copy.deepcopy(left_value),
            rvalue = copy.deepcopy(right_value)
        )
    
    def if_block(self, condition: pycparser.c_ast.Node, true_block: pycparser.c_ast.Compound, false_block: pycparser.c_ast.Compound | None = None) -> pycparser.c_ast.If:
        return pycparser.c_ast.If(
            cond = copy.deepcopy(condition),
            iftrue = copy.deepcopy(true_block),
            iffalse = copy.deepcopy(false_block)
        )
    
    def while_block(self, condition: pycparser.c_ast.Node, statement_block: pycparser.c_ast.Compound) -> pycparser.c_ast.While:
        return pycparser.c_ast.While(
            cond = copy.deepcopy(condition),
            stmt = copy.deepcopy(statement_block)
        )

    def function_call(self, name: str, arguments: list[pycparser.c_ast.Node]) -> pycparser.c_ast.Node:
        return pycparser.c_ast.FuncCall(
            pycparser.c_ast.ID(name),
            pycparser.c_ast.ExprList(copy.deepcopy(arguments))
        )
    
    def cast(self, target_type: ctypes.CTypes, expression: pycparser.c_ast.Node) -> pycparser.c_ast.Cast:
        return pycparser.c_ast.Cast(
            to_type = pycparser.c_ast.Typename(
                name=None, 
                quals=[], 
                align=None,
                type=pycparser.c_ast.TypeDecl(
                    declname=None, 
                    quals=[], 
                    align=None,
                    type=pycparser.c_ast.IdentifierType(names=self._integer_definitions[target_type].cname_list)
                )
            ),
            expr = copy.deepcopy(expression)
        )

    def declaration(self, variable_name: str, integer_type: ctypes.CTypes, initializer: pycparser.c_ast.Node | None = None) -> pycparser.c_ast.Decl:
        return pycparser.c_ast.Decl(
            name = variable_name,
            quals = [],
            align = [],
            storage = [],
            funcspec = [],
            type = pycparser.c_ast.TypeDecl(
                declname = variable_name,
                quals = [],
                align = None,
                type = pycparser.c_ast.IdentifierType(
                    names = self._integer_definitions[integer_type].cname_list
                )
            ),
            init = copy.deepcopy(initializer),
            bitsize = None
        )

class FrequentCodeCBuilder(abc.ABC):
    """
    An abstract class defining the interface that objects for constructing common c constructs will have (such as adding a constant to a variable)
    """

    def __init__(self, cbuilder: CBuilder, integer_definitions: ctypes.CTypeTable) -> None:
        """
        Create an instance of a frequent c builder

        @param cbuilder: A CBuilder that will be used to construct basic blocks of the code
        @param integer_definitions: A table defining the size of integer types
        """
        
        self._cbuilder = cbuilder
        self._integer_definitions = integer_definitions

    @abc.abstractmethod
    def define_initialized_variable(self, value: int, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        """
        Create an instance of a definition with a specific value

        @param value: The value to initalize the variable to
        @param variable_name: The name to use for the variable
        @param target_type: The integer type to use for the variable
        @return An object representing the definition of the variable
        """
        
        pass

    @abc.abstractmethod
    def define_initialized_variable_bytes(self, bytes_string: bytes, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        """
        Define a variable initalized to a value in a byte string format

        @param bytes_string: The value to initalize the variable to
        @param variable_name: The name to use for the variable
        @param target_type: The integer type to use for the variable
        @return An object representing the definition of the variable
        """
        
        pass
    
    @abc.abstractmethod
    def define_variable_address(self, operand_name: str, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        """
        Define a variable initalized to a value the address of another variable

        @param operand_name: The value of the variable to take the address of
        @param variable_name: The name of the variable to define
        @param target_type: The integer type to use for the variable
        @return An object representing the variable definition
        """
        
        pass

    @abc.abstractmethod
    def assign_constant(self, variable_name: str, number: int, target_type: ctypes.CTypes) -> pycparser.c_ast.Assignment:
        """
        Assign a constant to a variable

        @param variable_name: The name of the variable to assign to
        @param number: The number to assign to the variable
        @param target_type: The integer type of the variable
        @return An object representing the assignment
        """
        
        pass
    
    @abc.abstractmethod
    def add_constant(self, variable_name: str, number: int, target_type: ctypes.CTypes) -> pycparser.c_ast.Assignment:
        """
        Add a constant to a variable

        @param variable_name: The name of the variable to add a constant to
        @param number: The number to assign to the variable
        @param target_type: The type of the variable
        @return An object representing the assignment
        """
        
        pass

class StandardFrequentCodeCBuilder(FrequentCodeCBuilder):
    """
    Default builder to use to construct frequent c code blocks
    """

    def define_initialized_variable(self, value: int, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        constant = self._cbuilder.constant(
            target_type,
            value
        )

        return self._cbuilder.declaration(
            variable_name,
            target_type,
            constant
        )
    
    def define_initialized_variable_bytes(self, bytes_string: bytes, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        constant = self._cbuilder.constant(
            target_type,
            '0x' + bytes_string.hex()
        )

        return self._cbuilder.declaration(
            variable_name,
            target_type,
            constant
        )
    
    def define_variable_address(self, operand_name: str, variable_name: str, target_type: ctypes.CTypes) -> pycparser.c_ast.Decl:
        operand_variable = self._cbuilder.variable(
            operand_name
        )
        
        address_of_operand = self._cbuilder.unary_operation(
            coperators.UnaryCOperator.ADDRESS,
            operand_variable
        )

        built_cast = self._cbuilder.cast(
            target_type,
            address_of_operand
        )

        return self._cbuilder.declaration(
            variable_name,
            target_type,
            built_cast
        )

    def assign_constant(self, variable_name: str, number: int, target_type: ctypes.CTypes) -> pycparser.c_ast.Assignment:
        constant = self._cbuilder.constant(target_type, number)
        variable = self._cbuilder.variable(variable_name)
        return self._cbuilder.assignment(
            coperators.AssignmentCOperator.ASSIGNMENT,
            variable,
            constant
        )

    def add_constant(self, variable_name: str, number: int, target_type: ctypes.CTypes) -> pycparser.c_ast.Assignment:
        constant = self._cbuilder.constant(target_type, number)
        variable = self._cbuilder.variable(variable_name)
        return self._cbuilder.assignment(
            coperators.AssignmentCOperator.ADDITIVEASSIGNMENT,
            variable,
            constant
        )
