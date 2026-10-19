#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <ctype.h>

#define MAX 100
#define SIZE 100

int isConstant(const char s[])
{
    int i = 0;

    if (s[0] == '-' && s[1] != '\0')
        i = 1;

    if (s[i] == '\0')
        return 0;

    for (; s[i] != '\0'; i++)
    {
        if (!isdigit((unsigned char)s[i]))
            return 0;
    }

    return 1;
}

int main(void)
{
    int n, i;
    char line[SIZE];
    char dest[SIZE], op1[SIZE], op2[SIZE];
    char operator;
    int a, b, result;

    printf("Enter the number of TAC instructions: ");
    if (scanf("%d", &n) != 1 || n < 1 || n >= MAX)
    {
        printf("Invalid number of instructions.\n");
        return 1;
    }

    getchar();

    printf("Enter the TAC instructions:\n");

    printf("\nOptimized Three-Address Code:\n");

    for (i = 0; i < n; i++)
    {
        if (fgets(line, sizeof(line), stdin) == NULL)
            return 1;

        line[strcspn(line, "\n")] = '\0';

        if (sscanf(line, "%99s = %99s %c %99s",
                   dest, op1, &operator, op2) == 4)
        {
            if (isConstant(op1) && isConstant(op2))
            {
                a = atoi(op1);
                b = atoi(op2);

                switch (operator)
                {
                    case '+':
                        result = a + b;
                        break;

                    case '-':
                        result = a - b;
                        break;

                    case '*':
                        result = a * b;
                        break;

                    case '/':
                        if (b == 0)
                        {
                            printf("%s = %s %c %s"
                                   "  (division by zero; unchanged)\n",
                                   dest, op1, operator, op2);
                            continue;
                        }
                        result = a / b;
                        break;

                    default:
                        printf("%s\n", line);
                        continue;
                }

                printf("%s = %d\n", dest, result);
            }
            else
            {
                printf("%s\n", line);
            }
        }
        else if (sscanf(line, "%99s = %99s", dest, op1) == 2)
        {
            printf("%s\n", line);
        }
        else
        {
            printf("Invalid instruction: %s\n", line);
        }
    }

    return 0;
}
