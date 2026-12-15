'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  decideFamilyJoinRequest,
  FamilyApiError,
  type FamilyJoinRequest,
} from '@/app/data/familiesApi';

export default function FamilyJoinRequests({
  familyId,
  initialRequests,
}: {
  familyId: string;
  initialRequests: FamilyJoinRequest[];
}) {
  const router = useRouter();
  const [requests, setRequests] = useState(initialRequests);
  const [workingRequestId, setWorkingRequestId] = useState('');
  const [error, setError] = useState('');

  async function decide(
    requestId: string,
    decision: 'approve' | 'reject',
  ) {
    setError('');
    setWorkingRequestId(requestId);
    try {
      await decideFamilyJoinRequest(familyId, requestId, decision);
      setRequests((current) =>
        current.filter((request) => request.request_id !== requestId),
      );
      router.refresh();
    } catch (caughtError) {
      setError(
        caughtError instanceof FamilyApiError
          ? caughtError.message
          : 'Kunde inte behandla förfrågan.',
      );
    } finally {
      setWorkingRequestId('');
    }
  }

  return (
    <div className='mt-8'>
      <h3 className='text-xl font-semibold'>Förfrågningar om att gå med</h3>
      {error && (
        <p className='mt-3 text-red-300' role='alert'>
          {error}
        </p>
      )}
      {requests.length ? (
        <ul className='mt-4 space-y-4'>
          {requests.map((request) => (
            <li
              key={request.request_id}
              className='rounded-xl border border-theme-700 p-4'
            >
              <p className='font-medium text-white'>
                {request.requester_name ?? 'Namn saknas'}
              </p>
              <p className='text-theme-200'>{request.requester_email}</p>
              <p className='mt-1 text-sm text-theme-300'>
                Begärde{' '}
                {new Date(request.requested_at).toLocaleString('sv-SE', {
                  timeZone: 'UTC',
                })}
              </p>
              <div className='mt-4 flex gap-3'>
                <button
                  type='button'
                  disabled={workingRequestId !== ''}
                  onClick={() => decide(request.request_id, 'approve')}
                  className='rounded-full bg-theme-blue-700 px-4 py-2 font-medium text-white transition hover:bg-theme-blue-500 disabled:opacity-60'
                >
                  {workingRequestId === request.request_id
                    ? 'Behandlar...'
                    : 'Godkänn'}
                </button>
                <button
                  type='button'
                  disabled={workingRequestId !== ''}
                  onClick={() => decide(request.request_id, 'reject')}
                  className='rounded-full border border-theme-600 px-4 py-2 font-medium text-white transition hover:bg-theme-800 disabled:opacity-60'
                >
                  Avslå
                </button>
              </div>
            </li>
          ))}
        </ul>
      ) : (
        <p className='mt-3'>Inga väntande förfrågningar.</p>
      )}
    </div>
  );
}
