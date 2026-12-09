/* Controles aislados de ICU; no es un binding de producción. */
#include <stdio.h>
#include <stdlib.h>
#include <unicode/ubrk.h>
#include <unicode/ucol.h>
#include <unicode/uloc.h>
#include <unicode/unorm2.h>
#include <unicode/uset.h>
#include <unicode/uscript.h>
#include <unicode/usearch.h>
#include <unicode/uspoof.h>
#include <unicode/ustring.h>
#include <unicode/utrans.h>
#include <unicode/uchar.h>

#define CHECK(x) do { if (!(x)) { \
    fprintf(stderr, "Control failed at line %d: %s\n", __LINE__, \
            u_errorName(status)); return 1; } } while (0)

/* Imprime unidades UTF-16 sin introducir separadores ambiguos. */
static void print_units(const UChar *text, int32_t length) {
    for (int32_t i = 0; i < length; ++i) printf("%04x", text[i]);
    putchar('\n');
}

int main(void) {
    UErrorCode status = U_ZERO_ERROR;
    UVersionInfo version;
    u_getUnicodeVersion(version);
    printf("unicode\t%d.%d.%d\n", version[0], version[1], version[2]);
    UChar input[128], out[128], pattern[64];
    int32_t length = 0;
    u_strFromUTF8(input, 128, &length, "a😀e\u0301 ﬁ ①", -1, &status);
    CHECK(U_SUCCESS(status));
    const UNormalizer2 *normalizers[] = {
        unorm2_getNFCInstance(&status), unorm2_getNFDInstance(&status),
        unorm2_getNFKCInstance(&status), unorm2_getNFKDInstance(&status)
    };
    const char *forms[] = {"NFC", "NFD", "NFKC", "NFKD"};
    CHECK(U_SUCCESS(status));
    for (int i = 0; i < 4; ++i) {
        int32_t n = unorm2_normalize(normalizers[i], input, length,
                                    NULL, 0, &status);
        CHECK(status == U_BUFFER_OVERFLOW_ERROR && n > 0 && n < 128);
        status = U_ZERO_ERROR;
        n = unorm2_normalize(normalizers[i], input, length, out, 128,
                             &status);
        CHECK(U_SUCCESS(status));
        printf("normalization\t%s\t", forms[i]);
        print_units(out, n);
    }
    u_strFromUTF8(input, 128, &length, "a😀e\u0301. Otra frase.", -1,
                  &status);
    CHECK(U_SUCCESS(status));
    UBreakIteratorType modes[] = {UBRK_CHARACTER, UBRK_WORD, UBRK_SENTENCE};
    const char *names[] = {"character", "word", "sentence"};
    for (int i = 0; i < 3; ++i) {
        status = U_ZERO_ERROR;
        UBreakIterator *bi = ubrk_open(modes[i], "es_MX", input, length,
                                      &status);
        CHECK(bi && U_SUCCESS(status));
        printf("break_locale\t%s\t%s\t%s\n", names[i],
               ubrk_getLocaleByType(bi, ULOC_VALID_LOCALE, &status),
               u_errorName(status));
        int32_t start = ubrk_first(bi), end;
        while ((end = ubrk_next(bi)) != UBRK_DONE) {
            printf("break\t%s\t%d\t%d\t%d\n", names[i], start, end,
                   ubrk_getRuleStatus(bi));
            start = end;
        }
        ubrk_close(bi);
    }
    status = U_ZERO_ERROR;
    u_uastrcpy(pattern, "[[:Latin:]]");
    USet *set = uset_openPattern(pattern, -1, &status);
    CHECK(set && U_SUCCESS(status));
    printf("set\t%d\t%d\t%d\n", uset_contains(set, 0x00f1),
           uset_contains(set, 0x0430), uset_contains(set, 0x1f600));
    uset_close(set);
    printf("script\t%s\t%s\t%s\n",
           uscript_getName(uscript_getScript(0x00f1, &status)),
           uscript_getName(uscript_getScript(0x0430, &status)),
           uscript_getName(uscript_getScript(0x1f600, &status)));
    CHECK(U_SUCCESS(status));
    char locale[64];
    int32_t parsed = 0;
    uloc_forLanguageTag("es-MX", locale, 64, &parsed, &status);
    CHECK(U_SUCCESS(status) && parsed == 5);
    printf("locale\t%s\t%d\n", locale, parsed);
    USpoofChecker *spoof = uspoof_open(&status);
    CHECK(spoof && U_SUCCESS(status));
    int32_t confusable = uspoof_areConfusableUTF8(
        spoof, "paypal", -1, "pаypal", -1, &status);
    CHECK(U_SUCCESS(status) && confusable != 0);
    printf("confusable\t%d\n", confusable);
    int32_t distinct = uspoof_areConfusableUTF8(
        spoof, "casa", -1, "perro", -1, &status);
    CHECK(U_SUCCESS(status) && distinct == 0);
    printf("distinct\t%d\n", distinct);
    uspoof_close(spoof);
    u_strFromUTF8(input, 128, &length, "😀 Una canción mexicana", -1,
                  &status);
    u_uastrcpy(pattern, "cancion");
    UCollator *coll = ucol_open("es_MX", &status);
    CHECK(coll && U_SUCCESS(status));
    ucol_setStrength(coll, UCOL_PRIMARY);
    UStringSearch *search = usearch_openFromCollator(
        pattern, -1, input, length, coll, NULL, &status);
    CHECK(search && U_SUCCESS(status));
    int32_t pos = usearch_first(search, &status);
    CHECK(U_SUCCESS(status) && pos >= 0);
    printf("search\t%d\t%d\n", pos, usearch_getMatchedLength(search));
    usearch_close(search);
    ucol_close(coll);
    status = U_ZERO_ERROR;
    u_uastrcpy(pattern, "Latin-ASCII");
    UTransliterator *trans = utrans_openU(pattern, -1, UTRANS_FORWARD,
                                          NULL, 0, NULL, &status);
    CHECK(trans && U_SUCCESS(status));
    u_strFromUTF8(input, 128, &length, "México, niño, café", -1, &status);
    int32_t limit = length;
    utrans_transUChars(trans, input, &length, 128, 0, &limit, &status);
    CHECK(U_SUCCESS(status));
    printf("transliteration\t");
    print_units(input, length);
    utrans_close(trans);
    /* Un error positivo ya presente impide la operación. */
    status = U_ILLEGAL_ARGUMENT_ERROR;
    int32_t blocked = unorm2_normalize(normalizers[0], input, length,
                                       out, 128, &status);
    CHECK(U_FAILURE(status));
    printf("blocked\t%d\t%s\n", blocked, u_errorName(status));
    return 0;
}
