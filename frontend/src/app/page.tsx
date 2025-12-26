import Link from "next/link";
import { ArrowRight, BarChart3, PieChart, Wallet, Shield } from "lucide-react";

export default function Home() {
  return (
    <main className="min-h-screen">
      {/* Hero Section */}
      <div className="relative overflow-hidden">
        {/* Background Elements */}
        <div className="absolute inset-0 bg-gradient-to-br from-primary/10 via-transparent to-accent/10" />
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[800px] bg-primary/20 rounded-full blur-[120px] opacity-30" />
        
        {/* Navigation */}
        <nav className="relative z-10 flex items-center justify-between px-8 py-6 max-w-7xl mx-auto">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 rounded-xl bg-primary flex items-center justify-center">
              <Wallet className="w-5 h-5 text-white" />
            </div>
            <span className="font-display text-xl font-bold">BudgetTracker</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/auth/login" className="btn-ghost">
              Sign In
            </Link>
            <Link href="/auth/signup" className="btn-primary flex items-center gap-2">
              Get Started <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </nav>

        {/* Hero Content */}
        <div className="relative z-10 max-w-7xl mx-auto px-8 pt-20 pb-32">
          <div className="max-w-3xl">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 border border-white/10 mb-8">
              <span className="w-2 h-2 rounded-full bg-accent animate-pulse" />
              <span className="text-sm text-muted-foreground">Now with AI-powered insights</span>
            </div>
            
            <h1 className="text-5xl md:text-7xl font-display font-bold leading-tight mb-6">
              Take Control of Your{" "}
              <span className="text-gradient">Financial Future</span>
            </h1>
            
            <p className="text-xl text-muted-foreground mb-10 max-w-2xl">
              Track expenses, set budgets, and gain powerful insights into your spending habits. 
              Make smarter financial decisions with real-time analytics.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-4">
              <Link href="/auth/signup" className="btn-primary text-lg px-8 py-4 flex items-center justify-center gap-2">
                Start Free Trial <ArrowRight className="w-5 h-5" />
              </Link>
              <Link href="/auth/login" className="btn-secondary text-lg px-8 py-4 flex items-center justify-center">
                View Demo
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <section className="relative py-24 px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-display font-bold mb-4">
              Everything You Need to Manage Money
            </h2>
            <p className="text-muted-foreground text-lg max-w-2xl mx-auto">
              Powerful features designed to give you complete visibility and control over your finances.
            </p>
          </div>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              {
                icon: Wallet,
                title: "Expense Tracking",
                description: "Log every transaction with categories, tags, and detailed descriptions.",
                color: "bg-primary/10 text-primary",
              },
              {
                icon: BarChart3,
                title: "Budget Goals",
                description: "Set monthly limits per category and get alerts when you are overspending.",
                color: "bg-accent/10 text-accent",
              },
              {
                icon: PieChart,
                title: "Visual Analytics",
                description: "Beautiful charts showing where your money goes each month.",
                color: "bg-warning/10 text-warning",
              },
              {
                icon: Shield,
                title: "Bank-Level Security",
                description: "Your financial data is encrypted and protected at all times.",
                color: "bg-destructive/10 text-destructive",
              },
            ].map((feature) => (
              <div
                key={feature.title}
                className="stat-card group"
              >
                <div className={`w-12 h-12 rounded-xl ${feature.color} flex items-center justify-center mb-4 group-hover:scale-110 transition-transform`}>
                  <feature.icon className="w-6 h-6" />
                </div>
                <h3 className="font-display text-lg font-semibold mb-2">{feature.title}</h3>
                <p className="text-muted-foreground text-sm">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="relative py-24 px-8">
        <div className="max-w-4xl mx-auto text-center">
          <div className="glass rounded-2xl p-12 gradient-border">
            <h2 className="text-3xl md:text-4xl font-display font-bold mb-4">
              Ready to Start Saving?
            </h2>
            <p className="text-muted-foreground text-lg mb-8 max-w-xl mx-auto">
              Join thousands of users who have transformed their financial habits with BudgetTracker.
            </p>
            <Link href="/auth/signup" className="btn-primary text-lg px-8 py-4 inline-flex items-center gap-2">
              Create Free Account <ArrowRight className="w-5 h-5" />
            </Link>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-8 px-8">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
              <Wallet className="w-4 h-4 text-white" />
            </div>
            <span className="font-display font-bold">BudgetTracker</span>
          </div>
          <p className="text-muted-foreground text-sm">
            Built for your financial success.
          </p>
        </div>
      </footer>
    </main>
  );
}
