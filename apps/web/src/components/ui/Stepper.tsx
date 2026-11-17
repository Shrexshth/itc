import React from "react";
import { Check } from "lucide-react";

export interface StepItem {
  id: string | number;
  label: string;
  description?: string;
}

interface StepperProps {
  steps: StepItem[];
  activeStep: number;
  onStepClick?: (stepIndex: number) => void;
  className?: string;
}

export const Stepper: React.FC<StepperProps> = ({
  steps,
  activeStep,
  onStepClick,
  className = "",
}) => {
  return (
    <div className={`flex items-center justify-between w-full ${className}`}>
      {steps.map((step, index) => {
        const isCompleted = index < activeStep;
        const isCurrent = index === activeStep;

        return (
          <React.Fragment key={step.id}>
            <div
              className={`flex items-center gap-2.5 ${
                onStepClick && index <= activeStep ? "cursor-pointer" : ""
              }`}
              onClick={() => onStepClick && index <= activeStep && onStepClick(index)}
            >
              <div
                className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${
                  isCompleted
                    ? "bg-status-ok text-white"
                    : isCurrent
                    ? "bg-brand-600 text-white shadow-xs"
                    : "bg-surface-border text-content-muted"
                }`}
              >
                {isCompleted ? <Check className="w-3.5 h-3.5" /> : index + 1}
              </div>
              <div className="hidden sm:block">
                <span
                  className={`text-xs block font-semibold ${
                    isCurrent ? "text-navy-900" : "text-content-muted"
                  }`}
                >
                  {step.label}
                </span>
                {step.description && (
                  <span className="text-[10px] text-content-muted block">
                    {step.description}
                  </span>
                )}
              </div>
            </div>

            {index < steps.length - 1 && (
              <div
                className={`flex-1 mx-3 h-0.5 transition-colors ${
                  index < activeStep ? "bg-status-ok" : "bg-surface-border"
                }`}
              />
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};
