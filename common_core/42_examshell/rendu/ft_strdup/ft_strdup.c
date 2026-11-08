#include <stdlib.h>

char    *ft_strdup(char *src)
{
  char *new_str = "";
  int len = 0;
  int i = 0;

  while (src[len] != '\0')
    len++;

  new_str = malloc((sizeof(char) * len) + 1);
  while (src[i] != '\0')
  {
    new_str[i] = src[i];
    i++;
  }
  new_str[i] = '\0';
  return (new_str);
}
