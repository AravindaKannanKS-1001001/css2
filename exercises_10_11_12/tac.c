#include <stdio.h>
#include <string.h>
#include <ctype.h>

#define MAX 100

char expr[MAX];
char tac[MAX][MAX];
int count = 0;
int tempCount = 0;

/* An operand slot in expr[] that holds a byte from 1 to 9 (a non-printable
   control character, never produced by real input) stands for the temporary
   variable t1..t9; any other character is printed as itself. This lets a
   two-character name like "t1" be carried in a single char array slot. */
void formatOperand(char c, char *out)
{
    if (c >= 1 && c <= 9)
        sprintf(out, "t%d", c);
    else
        sprintf(out, "%c", c);
}

void generateTAC(void)
{
    int i, j;
    char temp[20];
    char leftStr[8], rightStr[8];

    /* Process multiplication and division */
    for (i = 0; expr[i] != '\0'; i++)
    {
        if (expr[i] == '*' || expr[i] == '/')
        {
            j = i - 1;
            while (j >= 0 && expr[j] == ' ')
                j--;

            char left = expr[j];
            char op = expr[i];

            j = i + 1;
            while (expr[j] == ' ')
                j++;

            char right = expr[j];

            sprintf(temp, "t%d", ++tempCount);
            formatOperand(left, leftStr);
            formatOperand(right, rightStr);
            sprintf(tac[count++], "%s = %s %c %s",
                    temp, leftStr, op, rightStr);

            /* Replace the operation with temporary variable */
            expr[i - 1] = (char) tempCount;
            expr[i] = ' ';
            expr[i + 1] = ' ';

            /* Supports single-digit temporary numbers only */
            if (tempCount > 9)
            {
                printf("Error: Maximum 9 temporary variables supported.\n");
                return;
            }

            i = 0;
        }
    }

    /* Process addition and subtraction */
    for (i = 0; expr[i] != '\0'; i++)
    {
        if (expr[i] == '+' || expr[i] == '-')
        {
            int j = i - 1;
            while (j >= 0 && expr[j] == ' ')
                j--;

            char left = expr[j];
            char op = expr[i];

            j = i + 1;
            while (expr[j] == ' ')
                j++;

            char right = expr[j];

            sprintf(temp, "t%d", ++tempCount);
            formatOperand(left, leftStr);
            formatOperand(right, rightStr);
            sprintf(tac[count++], "%s = %s %c %s",
                    temp, leftStr, op, rightStr);

            expr[i - 1] = (char) tempCount;
            expr[i] = ' ';
            expr[i + 1] = ' ';
            i = 0;
        }
    }

    printf("\nThree-Address Code:\n");
    for (i = 0; i < count; i++)
        printf("%s\n", tac[i]);
}

int main(void)
{
    printf("Enter an arithmetic expression: ");
    if (fgets(expr, sizeof(expr), stdin) == NULL)
        return 1;

    expr[strcspn(expr, "\n")] = '\0';

    generateTAC();

    return 0;
}
