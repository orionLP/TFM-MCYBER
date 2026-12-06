"""
Utilities related to pycparser types
"""

import enum
import dataclasses
from typing import Optional

class CTypes(enum.StrEnum):
    """
    Lists base c types
    """
    
    UNSIGNED_INT = 'unsigned_int'
    INT = 'int'
    UNSIGNED_SHORT = 'unsigned_short'
    SHORT = 'short'
    UNSIGNED_CHAR = 'unsigned_char'
    CHAR = 'char'
    UNSIGNED_LONG = 'unsigned_long'
    LONG = 'long'
    UNSIGNED_LONG_LONG = 'unsigned_long_long'
    LONG_LONG = 'long_long'
    FLOAT = 'float'
    DOUBLE = 'double'
    VOID = 'void'

class DerivedCTypes(enum.StrEnum):
    """
    Lists complex c types
    """
    
    ARRAY = 'array'
    POINTER = 'pointer'
    FUNCTION = 'function'

class UserDefinedTypes(enum.StrEnum):
    """
    Lists user defined types
    """
    
    UNION = 'union'
    STRUCT = 'struct'
    ENUM = 'enum'

@dataclasses.dataclass
class CTypeInfo():
    """
    Represents attributes associates with a type (such as its size)

    @ivar cname: Name of the type
    @ivar cname_list: A list containing each word of the type
    @ivar min_value: The minimum value that this type can have
    @ivar max_value: The maximum value that this type can have
    @ivar size: Number of bytes of the type
    @ivar enum_instance: An enumerator for classifying the type
    """
    
    cname: str
    cname_list: list[str]
    min_value: Optional[int] | None
    max_value: Optional[int] | None
    size: int | None
    enum_instance: CTypes | DerivedCTypes | UserDefinedTypes

@dataclasses.dataclass
class CTypeTable():
    """
    Represents a table to store information about each type given a specific target machine
    """
    
    unsigned_int: CTypeInfo
    int: CTypeInfo
    unsigned_short: CTypeInfo
    short: CTypeInfo
    unsigned_char: CTypeInfo
    char: CTypeInfo
    unsigned_long: CTypeInfo
    long: CTypeInfo
    unsigned_long_long: CTypeInfo
    long_long: CTypeInfo
    float: CTypeInfo
    double: CTypeInfo
    void: CTypeInfo
    pointer: CTypeInfo
    
    def __getitem__(self, ctype: CTypes | DerivedCTypes) -> CTypeInfo:
        """
        Enable key retrieval

        @param ctype: The type to retrieve
        @return The information regarding that type for the machine
        """
        
        return getattr(self, ctype.value)

    def __iter__(self):
        """
        Enable iteration

        @return The next type in CTypes and DerivedCTypes.POINTER at the end within this table
        """
        
        for ctype in CTypes:
            yield self[ctype]
        yield self[DerivedCTypes.POINTER]

# i686 (32-bit) Windows with MinGW GNU toolchain
I686PCWindowsGNU: CTypeTable = CTypeTable(
    unsigned_int=CTypeInfo('unsigned int', ['unsigned', 'int'], 0, 2**32 - 1, 4, CTypes.UNSIGNED_INT),
    int=CTypeInfo('int', ['int'], -(2**31), 2**31 - 1, 4, CTypes.INT),
    unsigned_short=CTypeInfo('unsigned short', ['unsigned', 'short'], 0, 2**16 - 1, 2, CTypes.UNSIGNED_SHORT),
    short=CTypeInfo('short', ['short'], -(2**15), 2**15 - 1, 2, CTypes.SHORT),
    unsigned_char=CTypeInfo('unsigned char', ['unsigned', 'char'], 0, 2**8 - 1, 1, CTypes.UNSIGNED_CHAR),
    char=CTypeInfo('char', ['char'], -(2**7), 2**7 - 1, 1, CTypes.CHAR),
    unsigned_long=CTypeInfo('unsigned long', ['unsigned', 'long'], 0, 2**32 - 1, 4, CTypes.UNSIGNED_LONG),
    long=CTypeInfo('long', ['long'], -(2**31), 2**31 - 1, 4, CTypes.LONG),
    unsigned_long_long=CTypeInfo('unsigned long long', ['unsigned', 'long', 'long'], 0, 2**64 - 1, 8, CTypes.UNSIGNED_LONG_LONG),
    long_long=CTypeInfo('long long', ['long', 'long'], -(2**63), 2**63 - 1, 8, CTypes.LONG_LONG),
    float=CTypeInfo('float', ['float'], None, None, 4, CTypes.FLOAT),
    double=CTypeInfo('double', ['double'], None, None, 8, CTypes.DOUBLE),
    void=CTypeInfo('void', ['void'], None, None, 0, CTypes.VOID),
    pointer=CTypeInfo('pointer',['void *'], 0, 2**32 - 1, 4, DerivedCTypes.POINTER)
)

def corresponding_ctype(info_table: CTypeTable, cname_list: list[str]) -> CTypes | DerivedCTypes:
    """
    Return the enum instance of a specific element in the info table

    @param info_table: The table to search in
    @param cname_list: A list containing each word of the type
    @return The enum type the asked type is, and None if it is not found
    """
    
    for item in info_table:
        if cname_list == item.cname_list:
            return item.enum_instance
    return None

def is_primitive(c_type: CTypes | DerivedCTypes) -> bool:
    """
    If a type is primitive

    @param c_type: The type to ask for
    @return True if c_type is in CTypes or a pointer
    """
    
    if c_type in CTypes:
        return True
    return c_type == DerivedCTypes.POINTER
