#include <unistd.h>

int main(int argc, char **argv)
{
    if (argc != 2 || argv[1][0] == '\0')
    {
        write(1, "\n", 1);
        return 1;
    }

    int i = 0;
    int print_char = 0;
    while (argv[1][i] != '\0')
    {
        if ((argv[1][0] >= 9 && argv[1][0] <= 13) || argv[1][0] == ' ')
            print_char = 0;
        else
            print_char = 1;
        if (print_char == 1)
            write(1, &argv[1][i], 1);
        i++;
    }
    write(1, "\n", 1);
}