import LoginForm from "@/components/auth/login-form";
import Modal from "@/components/modal";

export default function AuthModal() {
  return (
    <Modal>
      <LoginForm />
    </Modal>
  );
}
