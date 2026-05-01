import { HttpInterceptorFn } from '@angular/common/http';

export const actorInterceptor: HttpInterceptorFn = (req, next) => {
  const patched = req.clone({
    setHeaders: {
      'X-Actor-Id': 'demo-recruiter',
      'X-Actor-Role': 'recruiter',
    },
  });
  return next(patched);
};
