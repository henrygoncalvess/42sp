#include <unistd.h>

int main(int argc, char **argv)
{
  if (argc != 2)
    return 1;
  int len = 0;
  while (argv[1][len])
    len++;
  int end = len - 1;
  int print = 1;
  while (end > 0)
  {
    if ((argv[1][end] >= 9 && argv[1][end] <= 13) || argv[1][end] == ' ')
      end--;
    else
      write(1, &argv[1][end], 1);
    end--;
  }
}
