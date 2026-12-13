#include <unistd.h>

int main(int argc, char **argv)
{
  if (argc != 2)
  {
    write(1, "\n", 1);
    return 1;
  }
  if (argv[1][0] == '\0')
  {
    write(1, "\n", 1);
    return 1;
  }

  int i = 0;
  char letter = argv[1][0];

  while (letter)
  {
    if ((letter >= 'A' && letter <= 'Z') || (letter >= 'a' && letter <= 'z'))
    {
      int amount = 0;
      if (letter >= 'A' && letter <= 'Z')
        amount = letter - 'A';
      else if (letter >= 'a' && letter <= 'z')
        amount = letter - 'a';
      while (amount > 0)
      {
        write(1, &letter, 1);
        amount--;
      }
    }
    write(1, &letter, 1);
    i++;
    letter = argv[1][i];
  }
  write(1, "\n", 1);
}
