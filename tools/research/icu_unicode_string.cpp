/* Control de longitud UTF-16 de UnicodeString. */
#include <unicode/unistr.h>
#include <iostream>
int main() {
    auto text = icu::UnicodeString::fromUTF8("a😀b");
    std::cout << text.length() << "\t" << text.countChar32() << "\n";
    return text.length() == 4 && text.countChar32() == 3 ? 0 : 1;
}
