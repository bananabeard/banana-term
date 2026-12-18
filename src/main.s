.include "banana-term.inc"

.if .defined(ULTIMATE64)
    ULTIMATE64_TURBO_CONTROL = $d031
.endif

.rodata

.if .defined(__C128__) .or .defined(__PLUS4__)
    functionKeyCodes:
        .byte PETSCII_F1, PETSCII_F2, PETSCII_F3, PETSCII_F4, PETSCII_F5, PETSCII_F6, PETSCII_F7, PETSCII_F8
        .if .defined(__C128__)
            .byte PETSCII_RUN, PETSCII_FLASH_OFF
        .endif
.elseif .defined(__C64__)
    ; nothing to do
.else
    .assert 0, error, "target not supported"
.endif

.if .defined(ULTIMATE64)
    ultimate64TurboControl:
        .byte "Turbo control: "
        .byte $00

    ultimate64TurboControlDisabled:
        .byte "disabled"
        .byte PETSCII_RETURN
        .byte $00

    ultimate64TurboControlEnabled:
        .byte "enabled"
        .byte PETSCII_RETURN
        .byte $00
.endif

welcomeMessage:
    ; this initializes the screen variables:
    ;   clear: screenCursorOffset, screenCursorX, screenCursorY
    ;   reverse off: screenCursorReverse
    ;   color: screenCursorColor
    .byte PETSCII_CLEAR, PETSCII_REVERSE_OFF, PETSCII_FLASH_OFF, PETSCII_LOWER_CASE
    .byte TERMINAL_BANANA_COLOR_PETSCII, "Banana"
    .byte TERMINAL_TEXT_COLOR_PETSCII, "-Term v"
    .byte "1.5" ; #VERSION#
    .byte PETSCII_RETURN
    .byte $00

.code

; input:
;   a, x: pointer to driver
.proc _mainAssembly
        ; save serial driver address
        pha
        txa
        pha

        lda #TERMINAL_BACKGROUND_COLOR
        sta SCREEN_BACKGROUND_COLOR
        lda #TERMINAL_BORDER_COLOR
        sta SCREEN_BORDER_COLOR

        ; initialize zeropage variables
        .if .defined(CURSOR_SHOW)
            lda #0
            sta mainCursorOn
        .endif
        lda #PETSCII_LOCK_CASE
        kernalChrOut
        ; initialize zeropage screen variables, and show welcome message
        loadPointerY ptr2, welcomeMessage
        jsr screenPutString

        ; replace functionkey shortcuts to functionkey petscii control codes
        .if .defined(__C128__) .or .defined(__PLUS4__)
                sei
                ldx #FUNCTION_KEY_DEFINITIONS-1
            @functionKeysLoop:
                lda #$01
                sta FUNCTION_KEY_DEFINITION_DATA,x
                lda functionKeyCodes,X
                sta FUNCTION_KEY_DEFINITION_DATA+FUNCTION_KEY_DEFINITIONS,x
                dex
                bpl @functionKeysLoop
                cli
        .elseif .defined(__C64__)
            ; nothing to do
        .else
            .assert 0, error, "target not supported"
        .endif

        .if .defined(BELL_BORDER_COLOR) .or .defined(BELL_SOUND_VOLUME)
            jsr interruptSetup
        .endif

        ; restore serial driver address
        pla
        tax
        pla
        jsr netOpen

        .if .defined(ULTIMATE64)
                ; ultimate64 command interface is enabled
                loadPointerY ptr2, ultimate64TurboControl
                jsr screenPutString
                ; check turbo control
                lda ULTIMATE64_TURBO_CONTROL
                cmp #$ff
                beq @ultimate64TurboControlDisabled
                ; turbo control enabled
                loadPointerY ptr2, ultimate64TurboControlEnabled
                jsr screenPutString
                lda #$0f
                sta ULTIMATE64_TURBO_CONTROL
                jmp @ultimate64TurboControlEnd
            @ultimate64TurboControlDisabled:
                loadPointerY ptr2, ultimate64TurboControlDisabled
                jsr screenPutString
            @ultimate64TurboControlEnd:
        .endif

    @mainLoop:
        ; read keyboard
        kernalGetIn
        cmp #$00
        beq @keyboardEnd
        jsr netPut
    @keyboardEnd:

        ; read net
        jsr netGet
        bcc @noData
        ; got data
        .if .defined(CURSOR_SHOW)
            lda mainCursorOn
            beq @cursorOff
            ; cursor on
            lda #$00
            sta mainCursorOn
            jsr screenCursorOff
        .endif
    @cursorOff:
        lda netGetData
        jsr screenPutChar
        jmp @mainLoop
    @noData:
        .if .defined(CURSOR_SHOW)
            lda mainCursorOn
            bne @cursorOn
            ; cursor off
            lda #$01
            sta mainCursorOn
            jsr screenCursorOn
        .endif
    @cursorOn:
        jmp @mainLoop
.endproc

; a: border color
; clobbers: a, y, ptr1, ptr2, ptr3, pt4
.proc resetScreen
        pha
        .if .defined(BELL_BORDER_COLOR) .or .defined(BELL_SOUND_VOLUME)
            jsr interruptStopBell
        .endif
        pla
        sta SCREEN_BORDER_COLOR
        jsr screenPutControlCharLowerCase
        jsr screenPutControlCharReverseOff
        lda #TERMINAL_TEXT_COLOR
        sta screenCursorColor
        jsr screenMoveCursorNextLine
        rts
.endproc

; a: error code
; ptr2: message
; never returns
.proc showErrorAndHalt
        pha
        lda ptr2
        pha
        lda ptr2+1
        pha
        lda #TERMINAL_BORDER_COLOR_ERROR
        jsr resetScreen
        jsr screenPutString
        pla
        sta ptr2+1
        pla
        sta ptr2
        pla
        jsr screenPutHexByte
    @loop:
        jmp @loop
.endproc
