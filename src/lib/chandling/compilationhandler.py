"""
Module for handling the compilation of our decryption stubs and c programs
"""

import abc
import enum
import subprocess
import dataclasses

from pathlib import Path

@dataclasses.dataclass
class CompilationTool():
    """
    Represents a compiler

    @ivar compiler_name: The name of the compiler
    @ivar compiler_command: The command name to invoke the compiler
    """
    
    compiler_name: str
    compiler_command: str

class AvailableCompilationTools(enum.Enum):
    """
    Lists the set of compilers available to compile our c programs
    """
    
    CLANG = CompilationTool('clang','clang')

@dataclasses.dataclass
class Machine():
    """
    Represents a target machine we want to execute software at

    @ivar target_flag: The flag to tell compilers to compile for this machine type
    """
    
    target_flag: str

class TargetMachines(enum.Enum):
    """
    Lists the different machines we can compile code for
    """
    
    I686PCWindowsGNU = Machine("i686-pc-windows-gnu")

@dataclasses.dataclass
class Library():
    """
    Represents a DLL library

    @ivar library_name: The name of the library
    @ivar library_flag: The flag to tell the linker to link the library with the binary
    """
    
    library_name: str
    library_flag: str

class AvailableLibraries(enum.Enum):
    """
    Lists the different libraries we can link with
    """
    
    ACTIVEDS = Library("activeds", "-lactiveds")
    ADSLDPC = Library("adsldpc", "-ladsldpc")
    ADVAPI32 = Library("advapi32", "-ladvapi32")
    AUTHZ = Library("authz", "-lauthz")
    AVRT = Library("avrt", "-lavrt")
    BCRYPT = Library("bcrypt", "-lbcrypt")
    BTHPROPS = Library("bthprops", "-lbthprops")
    CFGMGR32 = Library("cfgmgr32", "-lcfgmgr32")
    CLFSW32 = Library("clfsw32", "-lclfsw32")
    CLUSAPI = Library("clusapi", "-lclusapi")
    CMUTIL = Library("cmutil", "-lcmutil")
    COMCTL32 = Library("comctl32", "-lcomctl32")
    COMDLG32 = Library("comdlg32", "-lcomdlg32")
    CRYPT32 = Library("crypt32", "-lcrypt32")
    CRYPTXML = Library("cryptxml", "-lcryptxml")
    D2D1 = Library("d2d1", "-ld2d1")
    D3D10 = Library("d3d10", "-ld3d10")
    D3D11 = Library("d3d11", "-ld3d11")
    D3D8 = Library("d3d8", "-ld3d8")
    D3D9 = Library("d3d9", "-ld3d9")
    D3DCOMPILER = Library("d3dcompiler", "-ld3dcompiler")
    D3DRM = Library("d3drm", "-ld3drm")
    D3DX9_38 = Library("d3dx9_38", "-ld3dx9_38")
    DAVCLNT = Library("davclnt", "-ldavclnt")
    DAVHLPR = Library("davhlpr", "-ldavhlpr")
    DDRAW = Library("ddraw", "-lddraw")
    DHCPCSVC = Library("dhcpcsvc", "-ldhcpcsvc")
    DHCPCSVC6 = Library("dhcpcsvc6", "-ldhcpcsvc6")
    DHCPSAPI = Library("dhcpsapi", "-ldhcpsapi")
    DINPUT = Library("dinput", "-ldinput")
    DISMAPI = Library("dismapi", "-ldismapi")
    DLCAPI = Library("dlcapi", "-ldlcapi")
    DNSAPI = Library("dnsapi", "-ldnsapi")
    DPLAYX = Library("dplayx", "-ldplayx")
    DPNADDR = Library("dpnaddr", "-ldpnaddr")
    DPNET = Library("dpnet", "-ldpnet")
    DPNLOBBY = Library("dpnlobby", "-ldpnlobby")
    DSOUND = Library("dsound", "-ldsound")
    DSROLE = Library("dsrole", "-ldsrole")
    DSSEC = Library("dssec", "-ldssec")
    DWMAPI = Library("dwmapi", "-ldwmapi")
    DWRITE = Library("dwrite", "-ldwrite")
    DXVA2 = Library("dxva2", "-ldxva2")
    EAPPCFG = Library("eappcfg", "-leappcfg")
    EAPPGNUI = Library("eappgnui", "-leappgnui")
    EAPPPRXY = Library("eappprxy", "-leappprxy")
    ELSCORE = Library("elscore", "-lelscore")
    EVR = Library("evr", "-levr")
    FAULTREP = Library("faultrep", "-lfaultrep")
    FWPUCLNT = Library("fwpuclnt", "-lfwpuclnt")
    GDI32 = Library("gdi32", "-lgdi32")
    GLAUX = Library("glaux", "-lglaux")
    HTTPAPI = Library("httpapi", "-lhttpapi")
    IMM32 = Library("imm32", "-limm32")
    IPHLPAPI = Library("iphlpapi", "-liphlpapi")
    ISCSIDSC = Library("iscsidsc", "-liscsidsc")
    KERNEL32 = Library("kernel32", "-lkernel32")
    KS = Library("ks", "-lks")
    KSECDD = Library("ksecdd", "-lksecdd")
    KSPROXY = Library("ksproxy", "-lksproxy")
    KTMW32 = Library("ktmw32", "-lktmw32")
    LOGONCLI = Library("logoncli", "-llogoncli")
    M = Library("m", "-lm")
    MAPI32 = Library("mapi32", "-lmapi32")
    MF = Library("mf", "-lmf")
    MFPLAT = Library("mfplat", "-lmfplat")
    MFREADWRITE = Library("mfreadwrite", "-lmfreadwrite")
    MMDEVAPI = Library("mmdevapi", "-lmmdevapi")
    MPR = Library("mpr", "-lmpr")
    MPRAPI = Library("mprapi", "-lmprapi")
    MQRT = Library("mqrt", "-lmqrt")
    MSCMS = Library("mscms", "-lmscms")
    MSCTF = Library("msctf", "-lmsctf")
    MSDMO = Library("msdmo", "-lmsdmo")
    MSDRM = Library("msdrm", "-lmsdrm")
    MSI = Library("msi", "-lmsi")
    MSVCR110 = Library("msvcr110", "-lmsvcr110")
    MSVCRT = Library("msvcrt", "-lmsvcrt")
    NCRYPT = Library("ncrypt", "-lncrypt")
    NDFAPI = Library("ndfapi", "-lndfapi")
    NETAPI32 = Library("netapi32", "-lnetapi32")
    NEWDEV = Library("newdev", "-lnewdev")
    NTDLL = Library("ntdll", "-lntdll")
    NTDSAPI = Library("ntdsapi", "-lntdsapi")
    NTOSKRNL = Library("ntoskrnl", "-lntoskrnl")
    OLE32 = Library("ole32", "-lole32")
    OLEAUT32 = Library("oleaut32", "-loleaut32")
    P2P = Library("p2p", "-lp2p")
    PATHCCH = Library("pathcch", "-lpathcch")
    PENWIN32 = Library("penwin32", "-lpenwin32")
    POWRPROF = Library("powrprof", "-lpowrprof")
    PRNTVPT = Library("prntvpt", "-lprntvpt")
    PROPSYS = Library("propsys", "-lpropsys")
    PSAPI = Library("psapi", "-lpsapi")
    QUARTZ = Library("quartz", "-lquartz")
    QUTIL = Library("qutil", "-lqutil")
    QWAVE = Library("qwave", "-lqwave")
    RASAPI32 = Library("rasapi32", "-lrasapi32")
    RASDLG = Library("rasdlg", "-lrasdlg")
    RESUTIL = Library("resutil", "-lresutil")
    RPCRT4 = Library("rpcrt4", "-lrpcrt4")
    RSTRTMGR = Library("rstrtmgr", "-lrstrtmgr")
    RTUTILS = Library("rtutils", "-lrtutils")
    RUNTIMEOBJECT = Library("runtimeobject", "-lruntimeobject")
    SENSAPI = Library("sensapi", "-lsensapi")
    SETUPAPI = Library("setupapi", "-lsetupapi")
    SHCORE = Library("shcore", "-lshcore")
    SHELL32 = Library("shell32", "-lshell32")
    SLC = Library("slc", "-lslc")
    SPOOLSS = Library("spoolss", "-lspoolss")
    SXS = Library("sxs", "-lsxs")
    SYNCHRONIZATION = Library("synchronization", "-lsynchronization")
    T2EMBED = Library("t2embed", "-lt2embed")
    TAPI32 = Library("tapi32", "-ltapi32")
    TBS = Library("tbs", "-ltbs")
    TXFW32 = Library("txfw32", "-ltxfw32")
    URL = Library("url", "-lurl")
    URLMON = Library("urlmon", "-lurlmon")
    USBCAMD = Library("usbcamd", "-lusbcamd")
    USER32 = Library("user32", "-luser32")
    USERENV = Library("userenv", "-luserenv")
    VDMDBG = Library("vdmdbg", "-lvdmdbg")
    VERSION = Library("version", "-lversion")
    VFW32 = Library("vfw32", "-lvfw32")
    VIRTDISK = Library("virtdisk", "-lvirtdisk")
    VSSAPI = Library("vssapi", "-lvssapi")
    WDSCLIENTAPI = Library("wdsclientapi", "-lwdsclientapi")
    WEBAUTHN = Library("webauthn", "-lwebauthn")
    WECAPI = Library("wecapi", "-lwecapi")
    WER = Library("wer", "-lwer")
    WEVTAPI = Library("wevtapi", "-lwevtapi")
    WIN32K = Library("win32k", "-lwin32k")
    WINDOWSAPP = Library("windowsapp", "-lwindowsapp")
    WINDOWSAPPCOMPAT = Library("windowsappcompat", "-lwindowsappcompat")
    WINDOWSCODECS = Library("windowscodecs", "-lwindowscodecs")
    WINHTTP = Library("winhttp", "-lwinhttp")
    WININET = Library("wininet", "-lwininet")
    WINMM = Library("winmm", "-lwinmm")
    WINPTHREAD = Library("winpthread", "-lwinpthread")
    WINSCARD = Library("winscard", "-lwinscard")
    WINSPOOL = Library("winspool", "-lwinspool")
    WINTRUST = Library("wintrust", "-lwintrust")
    WINUSB = Library("winusb", "-lwinusb")
    WKSCLI = Library("wkscli", "-lwkscli")
    WLANAPI = Library("wlanapi", "-lwlanapi")
    WOW32 = Library("wow32", "-lwow32")
    WS2_32 = Library("ws2_32", "-lws2_32")
    WSDAPI = Library("wsdapi", "-lwsdapi")
    WSNMP32 = Library("wsnmp32", "-lwsnmp32")
    WSOCK32 = Library("wsock32", "-lwsock32")
    WTSAPI32 = Library("wtsapi32", "-lwtsapi32")
    XAUDIO2_8 = Library("xaudio2_8", "-lxaudio2_8")
    XINPUT1_3 = Library("xinput1_3", "-lxinput1_3")

def library_identity(searched_name: str) -> AvailableLibraries | None:
    """
    Search for an ennumerator in AvailableLibraries that matches a library name

    @param searched_name: The library name to search for
    @return The ennumerator if it exists and None otherwise
    """
    
    for item in AvailableLibraries:
        if item.value.library_name == searched_name:
            return item
    return None

class CompilationHandler(abc.ABC):
    """
    This abstract class specifies the interface for objects that will compile c programs
    """
    
    def __init__(self, used_compiler: AvailableCompilationTools, used_machine: TargetMachines, used_libraries: list[AvailableLibraries]) -> None:
        """
        Create a new compilation handler

        @param used_compiler: Compiler to use 
        @param used_machine: Machine being targeted
        @param used_libraries: Libraries to link with
        """
        
        self.target = used_machine
        self.libraries = used_libraries
        self.compiler = used_compiler
    
    @property
    def compiler(self) -> AvailableCompilationTools:
        """
        Get the compiler being used

        @return The internally used compiler
        """
        
        return self._target_compiler

    @compiler.setter
    def compiler(self, new_compiler: AvailableCompilationTools) -> None:
        """
        Set the compiler being used

        @param new_compiler: The compiler to set
        """
        
        self._target_compiler = new_compiler
    
    @property
    def target(self) -> TargetMachines:
        """
        Get the machine being targeted

        @return The internally targeted machine
        """
        
        return self._target_machine

    @target.setter
    def target(self, target_machine: TargetMachines) -> None:
        """
        Set the machine being targeted

        @param target_machine: The machine being targeted
        """
        
        self._target_machine = target_machine   

    @property
    def libraries(self) -> list[AvailableLibraries]:
        """
        Get the libraries to link with

        @return The libraries to link with
        """
        
        return self._target_libraries
    
    @libraries.setter
    def libraries(self, list_of_libraries: list[AvailableLibraries]) -> None:
        """
        Set the libraries to link with

        @param list_of_libraries: The list of libraries to link with now
        """
        
        self._target_libraries = list_of_libraries
    
    @abc.abstractmethod
    def compile_file(self, target_file: str, output_file: str | None) -> bool:
        """
        Compile a file and place the result in an output file

        @param target_file: The file to compile
        @param output_file: The output file to write the result to
        """
        
        pass

class StandardCompilationHandler(CompilationHandler):
    """
    Default compilation handler to use for compiling our c programs
    """

    def compile_file(self, target_file: str, output_file: str | None) -> bool:
        executable_name = self.compiler.value.compiler_command
        target_machine = self.target.value.target_flag
        library_flags = [item.value.library_flag for item in self.libraries]
        
        input_path = Path(target_file).expanduser().resolve(strict=True)
        if not input_path.is_file():
            raise ValueError('Path is not a file')
        output_path = Path(output_file).expanduser().resolve(strict=False)
        # -O0 compilation is mandatory, as we will need to avoid the compiler optimizing away our obfuscation
        final_command = [executable_name, '--target=' + target_machine, '-O0', '-o', str(output_path), str(input_path)] + library_flags
            
        result = subprocess.run(final_command, capture_output=True, timeout=30)
        print(result.stderr)
        return result.returncode == 0
        
