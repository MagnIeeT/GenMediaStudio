import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { Assistant } from "./assistant";

vi.mock("@/components/ui/assistant/thread", () => ({
  Thread: () => <div>Mocked Thread</div>,
}));

describe("Assistant", () => {
  it("should render the mocked thread", () => {
    render(<Assistant />);

    const thread = screen.getByText("Mocked Thread");
    expect(thread).toBeInTheDocument();
  });
});
