import { test, expect } from '@playwright/test';

const TEAM_ID = 'test-team-e2e';
let brandKitId: string;

test.describe.serial('Brand Kit API', () => {
  test.afterAll(async ({ request }) => {
    // Clean up any created brand kits
    if (brandKitId) {
      await request.delete(`/brand-kits/${brandKitId}/team/${TEAM_ID}`);
    }
  });

  test('should create a new brand kit', async ({ request }) => {
    const response = await request.post(`/brand-kits/team/${TEAM_ID}`, {
      data: {
        name: 'My E2E Test Brand Kit',
        colors: {
          primary_color: '#FF0000',
          secondary_color: '#00FF00',
          accent_color: '#0000FF',
        },
        logo_set: {
          primary_logo: 'https://example.com/logo.png',
        },
        font_family: 'Arial',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.success).toBe(true);
    expect(body.payload.id).toBeDefined();
    brandKitId = body.payload.id;
  });

  test('should get a specific brand kit', async ({ request }) => {
    expect(brandKitId).toBeDefined();
    const response = await request.get(`/brand-kits/${brandKitId}/team/${TEAM_ID}`);
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.id).toBe(brandKitId);
    expect(body.name).toBe('My E2E Test Brand Kit');
  });

  test('should get all brand kits for a team', async ({ request }) => {
    const response = await request.get(`/brand-kits/team/${TEAM_ID}`);
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(Array.isArray(body)).toBe(true);
    expect(body.length).toBeGreaterThan(0);
  });

  test('should update a brand kit', async ({ request }) => {
    expect(brandKitId).toBeDefined();
    const response = await request.put(`/brand-kits/${brandKitId}/team/${TEAM_ID}`, {
      data: {
        name: 'My Updated E2E Test Brand Kit',
        colors: {
          primary_color: '#FFFFFF',
          secondary_color: '#000000',
          accent_color: '#CCCCCC',
        },
        logo_set: {
          primary_logo: 'https://example.com/logo_updated.png',
        },
        font_family: 'Times New Roman',
      },
    });
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.success).toBe(true);
    expect(body.payload.id).toBe(brandKitId);

    // Verify the update
    const getResponse = await request.get(`/brand-kits/${brandKitId}/team/${TEAM_ID}`);
    const getBody = await getResponse.json();
    expect(getBody.name).toBe('My Updated E2E Test Brand Kit');
  });

  test('should delete a brand kit', async ({ request }) => {
    expect(brandKitId).toBeDefined();
    const response = await request.delete(`/brand-kits/${brandKitId}/team/${TEAM_ID}`);
    expect(response.status()).toBe(200);
    const body = await response.json();
    expect(body.message).toBe('Brand kit deleted successfully');

    // Verify it's gone
    const getResponse = await request.get(`/brand-kits/${brandKitId}/team/${TEAM_ID}`);
    expect(getResponse.status()).toBe(404);
    brandKitId = ''; // Clear it so afterAll doesn't try to delete again
  });

  test('should return 404 for a non-existent brand kit', async ({ request }) => {
    const response = await request.get(`/brand-kits/this-does-not-exist/team/${TEAM_ID}`);
    expect(response.status()).toBe(404);
  });
});
