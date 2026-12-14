import { z } from 'zod';

export const loginSchema = z.object({
  email: z.email('Ange en giltig e-postadress.'),
  password: z.string().min(1, 'Ange ditt lösenord.'),
});

export type LoginFormValues = z.infer<typeof loginSchema>;
