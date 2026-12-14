import { z } from 'zod';

export const registerSchema = z
  .object({
    email: z.email('Ange en giltig e-postadress.'),
    firstName: z
      .string()
      .trim()
      .min(1, 'Ange ditt förnamn.')
      .max(50, 'Förnamnet får inte vara längre än 50 tecken.'),
    lastName: z
      .string()
      .trim()
      .min(1, 'Ange ditt efternamn.')
      .max(50, 'Efternamnet får inte vara längre än 50 tecken.'),
    password: z.string().min(8, 'Lösenordet måste vara minst 8 tecken.'),
    confirmPassword: z.string().min(1, 'Bekräfta ditt lösenord.'),
  })
  .refine((values) => values.password === values.confirmPassword, {
    message: 'Lösenorden matchar inte.',
    path: ['confirmPassword'],
  });

export type RegisterFormValues = z.infer<typeof registerSchema>;
