#include <hunspell.h>
#include <string.h>

#define CHECK(symbol, signature) \
    _Static_assert(_Generic(&(symbol), signature: 1, default: 0), #symbol)

CHECK(Hunspell_create, Hunhandle *(*)(const char *, const char *));
CHECK(Hunspell_destroy, void (*)(Hunhandle *));
CHECK(Hunspell_get_dic_encoding, char *(*)(Hunhandle *));
CHECK(Hunspell_spell, int (*)(Hunhandle *, const char *));
CHECK(Hunspell_suggest, int (*)(Hunhandle *, char ***, const char *));
CHECK(Hunspell_analyze, int (*)(Hunhandle *, char ***, const char *));
CHECK(Hunspell_stem, int (*)(Hunhandle *, char ***, const char *));
CHECK(Hunspell_generate, int (*)(Hunhandle *, char ***, const char *, const char *));
CHECK(Hunspell_free_list, void (*)(Hunhandle *, char ***, int));

int main(int argc, char **argv)
{
    if (argc != 3) return 2;
    Hunhandle *handle = Hunspell_create(argv[1], argv[2]);
    if (!handle) return 3;
    const char *encoding = Hunspell_get_dic_encoding(handle);
    const int valid = encoding && strlen(encoding) && Hunspell_spell(handle, "casa") == 1;
    char **items = 0;
    int count = Hunspell_suggest(handle, &items, "cassa");
    if (count >= 0) Hunspell_free_list(handle, &items, count);
    count = Hunspell_analyze(handle, &items, "casas");
    if (count >= 0) Hunspell_free_list(handle, &items, count);
    count = Hunspell_stem(handle, &items, "casas");
    if (count >= 0) Hunspell_free_list(handle, &items, count);
    count = Hunspell_generate(handle, &items, "casa", "casas");
    if (count >= 0) Hunspell_free_list(handle, &items, count);
    Hunspell_destroy(handle);
    return valid ? 0 : 4;
}
