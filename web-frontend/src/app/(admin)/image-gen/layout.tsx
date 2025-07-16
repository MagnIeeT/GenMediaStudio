export default function Layout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <div className="container flex flex-col flex-1 gap-6 px-6 py-8 sm:px-10 lg:px-12">
      {children}
    </div>
  );
}
