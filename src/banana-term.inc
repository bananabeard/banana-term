.include "cbm_kernal.inc"
.include "zeropage.inc"

.if .not .defined(ULTIMATE64)
    .include "ser-error.inc"
    .include "ser-kernel.inc"
.endif

.if .defined(__C128__)
    .include "banana-c128.inc"
.elseif .defined(__C64__)
    .include "banana-c64.inc"
.elseif .defined(__PLUS4__)
    .include "banana-plus4.inc"
.else
    .assert 0, error, "target not supported"
.endif

BELL_BORDER_COLOR = COLOR_YELLOW ; ##BELL_BORDER_COLOR
BELL_RASTER_INTERRUPTS = 3*RASTER_INTERRUPTS_PER_SCREEN ; ##BELL_RASTER_INTERRUPTS

;CURSOR_SCREEN_CODE = $66 ; ##CURSOR_SCREEN_CODE
CURSOR_SHOW = 1 ; ##CURSOR_SHOW

;DISABLE_CHECKS = 1 ; ##DISABLE_CHECKS

PETSCII_WHITE = $05
PETSCII_BELL = $07
PETSCII_RETURN = $0d
PETSCII_LOWER_CASE = $0e
PETSCII_RUN = $83
PETSCII_FLASH_OFF = $84
PETSCII_F1 = $85
PETSCII_F3 = $86
PETSCII_F5 = $87
PETSCII_F7 = $88
PETSCII_F2 = $89
PETSCII_F4 = $8a
PETSCII_F6 = $8b
PETSCII_F8 = $8c
PETSCII_UPPER_CASE = $8e
PETSCII_REVERSE_OFF = $92
PETSCII_CLEAR = $93
PETSCII_YELLOW = $9e

SCREEN_CODE_REVERSE = $80
SCREEN_CODE_SPACE = $20

SCREEN_HEIGHT = 25
SCREEN_WIDTH = 40

TERMINAL_BACKGROUND_COLOR     = COLOR_BLACK ; ##TERMINAL_BACKGROUND_COLOR
TERMINAL_BANANA_COLOR_PETSCII = PETSCII_YELLOW ; ##TERMINAL_BANANA_COLOR_PETSCII
TERMINAL_BORDER_COLOR         = COLOR_BLACK ; ##TERMINAL_BORDER_COLOR
.if .defined(ULTIMATE64)
    TERMINAL_BORDER_COLOR_DISCONNECTED = COLOR_BLUE ; ##TERMINAL_BORDER_COLOR_DISCONNECTED
.endif
TERMINAL_BORDER_COLOR_ERROR   = COLOR_RED ; ##TERMINAL_BORDER_COLOR_ERROR
TERMINAL_TEXT_COLOR           = COLOR_WHITE ; ##TERMINAL_TEXT_COLOR
TERMINAL_TEXT_COLOR_PETSCII   = PETSCII_WHITE ; ##TERMINAL_TEXT_COLOR_PETSCII

.if .defined(BELL_KERNAL) .and .defined(BELL_SOUND_VOLUME)
    .assert 0, error, "cannot have both kernal and sound bells"
.endif
.if .defined(BELL_SOUND_FREQUENCY) .and .not .defined(DISABLE_CHECKS)
    .if .defined(__C128__) .or .defined(__C64__)
        .if BELL_SOUND_FREQUENCY<0 .or BELL_SOUND_FREQUENCY>=65536
            .assert 0, error, "bell sound frequency must be in the range [0, 65535]"
        .endif
    .elseif .defined(__PLUS4__)
        .if BELL_SOUND_FREQUENCY<0 .or BELL_SOUND_FREQUENCY>=1024
            .assert 0, error, "bell sound frequency must be in the range [0, 1023]"
        .endif
    .else
        .assert 0, error, "target not supported"
    .endif
.endif
.if .defined(BELL_SOUND_VOLUME) .and .not .defined(DISABLE_CHECKS)
    .if .defined(__C128__) .or .defined(__C64__)
        .if BELL_SOUND_VOLUME<0 .or BELL_SOUND_VOLUME>=16
            .assert 0, error, "bell sound volume must be in the range [0, 15]"
        .endif
    .elseif .defined(__PLUS4__)
        .if BELL_SOUND_VOLUME<0 .or BELL_SOUND_VOLUME>=9
            .assert 0, error, "bell sound volume must be in the range [0, 8]"
        .endif
    .else
        .assert 0, error, "target not supported"
    .endif
.endif

; clobbers: x
.macro loadPointerX pointer, address
    ldx #<address
    stx pointer
    ldx #>address
    stx pointer+1
.endmacro

; clobbers: y
.macro loadPointerY pointer, address
    ldy #<address
    sty pointer
    ldy #>address
    sty pointer+1
.endmacro

.if .defined(BELL_BORDER_COLOR) .or .defined(BELL_SOUND_VOLUME) .or .defined(BELL_KERNAL)
    .global interruptBell
.endif
.if .defined(BELL_BORDER_COLOR) .or .defined(BELL_SOUND_VOLUME)
    .global interruptSetup
    .global interruptStopBell
.endif

.global _mainAssembly

.global memcpyDoubleAscending
.global memset

.global netGet
.global netOpen
.global netPut

.global resetScreen

.if .defined(CURSOR_SHOW)
    .global screenCursorOff
    .global screenCursorOn
.endif
.global screenMoveCursorNextLine
.global screenPutChar
.global screenPutControlCharLowerCase
.global screenPutHexByte
.global screenPutString

.global showErrorAndHalt

; zeropage variables
; check cc65/libsrc/runtime/zeropage.s variables
; ptr1/2/3/4 are used, the rest are not
.assert 2 = sreg-c_sp, error, "c_sp is not 2 bytes"
.assert 2 = regsave-sreg, error, "sreg is not 2 bytes"
.assert 4 = ptr1-regsave, error, "regsize is not 4 bytes"
.assert 2 = ptr2-ptr1, error, "ptr1 is not 2 bytes"
.assert 2 = ptr3-ptr2, error, "ptr2 is not 2 bytes"
.assert 2 = ptr4-ptr3, error, "ptr3 is not 2 bytes"
.assert 2 = tmp1-ptr4, error, "ptr4 is not 2 bytes"
.assert 1 = tmp2-tmp1, error, "tmp1 is not 1 byte"
.assert 1 = tmp3-tmp2, error, "tmp2 is not 1 byte"
.assert 1 = tmp4-tmp3, error, "tmp3 is not 1 byte"
.assert 1 = regbank-tmp4, error, "tmp4 is not 1 byte"
.assert 6 = regbanksize, error, "regbank is not 6 bytes"
; zeropage variable locations
netGetData = c_sp ; 1 byte
; the next 5 screen variables consume the whole regbank
screenCursorColor = regbank ; 1 byte
screenCursorOffset = regbank+1 ; 2 bytes
screenCursorReverse = regbank+3 ; 1 byte
screenCursorX = regbank+4 ; 1 byte
screenCursorY = regbank+5 ; 1 byte
.if .defined(BELL_BORDER_COLOR) .or .defined(BELL_SOUND_VOLUME)
    interruptAcknowledgeInterrupt = c_sp+1 ; 1 byte
    interruptBellRemainingTime = sreg ; 1 byte
.endif
.if .defined(CURSOR_SHOW)
    mainCursorOn = sreg+1 ; 1 byte
    screenCursorColorBelow = regsave ; 1 byte
    .if .defined(CURSOR_SCREEN_CODE)
        screenCursorScreenCodeBelow = regsave+1 ; 1 byte
    .endif
.endif
.if .defined(ULTIMATE64)
    netUltimateExecuteStatusCode = regsave+2 ; 1 byte
    netUltimateReadSocketBufferSize = regsave+3 ; 1 byte
.endif
