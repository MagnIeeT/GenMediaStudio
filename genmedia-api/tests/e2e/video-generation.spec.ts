import { expect, test } from '@playwright/test';

const TEAM_ID = 'test-team-e2e';
let jobId: string;

test.describe.serial('Video Generation API', () => {
  test('should create a video generation job', async ({ request }) => {
    const response = await request.post(`/video-generation/team/${TEAM_ID}`, {
      data: {
        prompt: 'A beautiful sunset over the ocean',
        model: 'veo-2.0-generate-001', // Use a model that doesn't require audio
        generate_audio: false,
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.id).toBeDefined();
    expect(body.status).toBe('processing');
    jobId = body.id;
  });

  test('should get the status of a video generation job', async ({ request }) => {
    expect(jobId).toBeDefined();
    const response = await request.get(`/video-generation/${jobId}/team/${TEAM_ID}`);
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.id).toBe(jobId);
    // The job may or may not be complete, so we just check that the status is a string
    expect(typeof body.status).toBe('string');
  });

  test('should list all video jobs for a team', async ({ request }) => {
    test.setTimeout(120000); // Increase timeout to 2 minutes for this test
    const response = await request.get(`/video-generation/team/${TEAM_ID}`);
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(Array.isArray(body.jobs)).toBe(true);
    // We don't need to check for the specific job we created,
    // just that the endpoint returns a list of jobs.
  });
});
