#include <stdio.h>
#include <string.h>

#define MAX 100
#define SIZE 100

int main(void)
{
    int n, i;
    char line[SIZE];
    char dest[SIZE], op1[SIZE], op2[SIZE];
    char operator;

    printf("Enter the number of TAC instructions: ");
    scanf("%d", &n);

    getchar();  /* Consume newline */

    printf("Enter the TAC instructions:\n");

    printf("\nGenerated Target Code:\n");

    for (i = 0; i < n; i++)
    {
        if (fgets(line, sizeof(line), stdin) == NULL)
            return 1;

        line[strcspn(line, "\n")] = '\0';

        /* Check for an arithmetic instruction */
        if (sscanf(line, "%99s = %99s %c %99s",
                   dest, op1, &operator, op2) == 4)
        {
            printf("MOV R0, %s\n", op1);

            switch (operator)
            {
                case '+':
                    printf("ADD R0, %s\n", op2);
                    break;

                case '-':
                    printf("SUB R0, %s\n", op2);
                    break;

                case '*':
                    printf("MUL R0, %s\n", op2);
                    break;

                case '/':
                    printf("DIV R0, %s\n", op2);
                    break;

                default:
                    printf("Invalid operator: %c\n", operator);
                    continue;
            }

            printf("MOV %s, R0\n", dest);
        }
        /* Check for a simple assignment */
        else if (sscanf(line, "%99s = %99s",
                        dest, op1) == 2)
        {
            printf("MOV R0, %s\n", op1);
            printf("MOV %s, R0\n", dest);
        }
        else
        {
            printf("Invalid TAC instruction: %s\n", line);
        }
    }

    return 0;
}
