"""
Evaluation and Visualization Module
Provides metrics, analysis, and matplotlib visualizations for reporting
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sklearn.metrics import (
    accuracy_score, confusion_matrix, classification_report, 
    precision_recall_fscore_support
)
from pathlib import Path
import json


class MLEvaluator:
    """
    Evaluates emotion classification model performance.
    Computes accuracy, confusion matrix, precision, recall, F1.
    """
    
    def __init__(self):
        """Initialize evaluator."""
        self.predictions = []
        self.ground_truth = []
    
    def add_batch(self, y_true, y_pred):
        """Add predictions for evaluation."""
        self.ground_truth.extend(y_true)
        self.predictions.extend(y_pred)
    
    def compute_metrics(self):
        """
        Compute all ML metrics.
        
        Returns:
            dict with accuracy, precision, recall, f1, confusion matrix
        """
        if len(self.predictions) == 0:
            raise ValueError("No predictions added for evaluation")
        
        y_true = np.array(self.ground_truth)
        y_pred = np.array(self.predictions)
        
        # Overall accuracy
        acc = accuracy_score(y_true, y_pred)
        
        # Per-class metrics
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_true, y_pred, average=None, zero_division=0
        )
        
        # Confusion matrix
        conf_matrix = confusion_matrix(y_true, y_pred)
        
        return {
            'accuracy': float(acc),
            'per_class_metrics': {
                'precision': [float(p) for p in precision],
                'recall': [float(r) for r in recall],
                'f1': [float(f) for f in f1]
            },
            'confusion_matrix': conf_matrix.tolist(),
            'classification_report': classification_report(y_true, y_pred, output_dict=True)
        }
    
    def visualize_confusion_matrix(self, output_path='visualizations/confusion_matrix.png'):
        """
        Create confusion matrix heatmap.
        
        Args:
            output_path: where to save the figure
        """
        metrics = self.compute_metrics()
        conf_matrix = np.array(metrics['confusion_matrix'])
        
        emotion_labels = ['Engaged', 'Confused', 'Frustrated', 'Bored']
        
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Create heatmap
        im = ax.imshow(conf_matrix, cmap='Blues', aspect='auto')
        
        # Set ticks and labels
        ax.set_xticks(np.arange(4))
        ax.set_yticks(np.arange(4))
        ax.set_xticklabels(emotion_labels)
        ax.set_yticklabels(emotion_labels)
        
        # Rotate labels
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        # Add text annotations
        for i in range(4):
            for j in range(4):
                text = ax.text(j, i, conf_matrix[i, j],
                              ha="center", va="center", color="black", fontsize=12)
        
        ax.set_ylabel('True Label', fontsize=12)
        ax.set_xlabel('Predicted Label', fontsize=12)
        ax.set_title('Emotion Classification Confusion Matrix', fontsize=14, fontweight='bold')
        
        fig.colorbar(im, ax=ax, label='Count')
        fig.tight_layout()
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Confusion matrix saved to {output_path}")
        plt.close()
    
    def visualize_metrics_summary(self, output_path='visualizations/metrics_summary.png'):
        """
        Create bar plot of precision, recall, F1 per emotion.
        
        Args:
            output_path: where to save the figure
        """
        metrics = self.compute_metrics()
        per_class = metrics['per_class_metrics']
        emotion_labels = ['Engaged', 'Confused', 'Frustrated', 'Bored']
        
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        
        x = np.arange(len(emotion_labels))
        width = 0.6
        
        # Precision
        axes[0].bar(x, per_class['precision'], width, color='skyblue')
        axes[0].set_ylabel('Precision', fontsize=11)
        axes[0].set_title('Precision by Emotion', fontsize=12, fontweight='bold')
        axes[0].set_xticks(x)
        axes[0].set_xticklabels(emotion_labels, rotation=45, ha='right')
        axes[0].set_ylim([0, 1])
        
        # Recall
        axes[1].bar(x, per_class['recall'], width, color='lightgreen')
        axes[1].set_ylabel('Recall', fontsize=11)
        axes[1].set_title('Recall by Emotion', fontsize=12, fontweight='bold')
        axes[1].set_xticks(x)
        axes[1].set_xticklabels(emotion_labels, rotation=45, ha='right')
        axes[1].set_ylim([0, 1])
        
        # F1
        axes[2].bar(x, per_class['f1'], width, color='salmon')
        axes[2].set_ylabel('F1 Score', fontsize=11)
        axes[2].set_title('F1 Score by Emotion', fontsize=12, fontweight='bold')
        axes[2].set_xticks(x)
        axes[2].set_xticklabels(emotion_labels, rotation=45, ha='right')
        axes[2].set_ylim([0, 1])
        
        fig.suptitle(f'Model Performance Metrics (Overall Accuracy: {metrics["accuracy"]:.3f})', 
                    fontsize=14, fontweight='bold')
        fig.tight_layout()
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Metrics summary saved to {output_path}")
        plt.close()


class RLEvaluator:
    """
    Evaluates RL agent learning progress.
    Tracks cumulative rewards, Q-value convergence, exploration rate.
    """
    
    @staticmethod
    def visualize_training_progress(episode_rewards, 
                                   output_path='visualizations/rl_training_progress.png'):
        """
        Create plot of cumulative reward over episodes.
        
        Args:
            episode_rewards: list of rewards per episode
            output_path: where to save the figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 4))
        
        episodes = np.arange(len(episode_rewards))
        
        # Raw rewards
        ax1.plot(episodes, episode_rewards, alpha=0.5, label='Per-Episode Reward')
        
        # Moving average (window=10)
        window = min(10, len(episode_rewards) // 5)
        if window > 1:
            moving_avg = np.convolve(episode_rewards, 
                                    np.ones(window)/window, 
                                    mode='valid')
            ax1.plot(np.arange(window-1, len(episode_rewards)), 
                    moving_avg, 
                    'r-', 
                    linewidth=2, 
                    label=f'Moving Average ({window} episodes)')
        
        ax1.set_xlabel('Episode', fontsize=11)
        ax1.set_ylabel('Cumulative Reward', fontsize=11)
        ax1.set_title('RL Agent Training Progress', fontsize=12, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Cumulative reward
        cumsum = np.cumsum(episode_rewards)
        ax2.fill_between(episodes, cumsum, alpha=0.3, color='green')
        ax2.plot(episodes, cumsum, 'g-', linewidth=2)
        ax2.set_xlabel('Episode', fontsize=11)
        ax2.set_ylabel('Cumulative Reward', fontsize=11)
        ax2.set_title('Total Accumulated Reward', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        fig.tight_layout()
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"RL training progress saved to {output_path}")
        plt.close()
    
    @staticmethod
    def visualize_q_table_heatmap(q_table_summary, 
                                 output_path='visualizations/q_table_heatmap.png'):
        """
        Create heatmap of Q-table values for selected states.
        
        Args:
            q_table_summary: dict mapping states to action Q-values
            output_path: where to save the figure
        """
        # Prepare data
        emotion_names = ['Engaged', 'Confused', 'Frustrated', 'Bored']
        performance_names = ['Low', 'Medium', 'High']
        action_names = ['Show Hint', 'Reduce Diff', 'Encourage', 'Continue']
        
        # Create a matrix for visualization (first emotion for each performance level)
        q_values = np.zeros((len(performance_names), len(action_names)))
        
        for i, perf in enumerate(performance_names):
            state_key = f"Engaged_{perf}"
            if state_key in q_table_summary:
                for j, action in enumerate(action_names):
                    if action in q_table_summary[state_key]:
                        q_values[i, j] = q_table_summary[state_key][action]
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        im = ax.imshow(q_values, cmap='RdYlGn', aspect='auto')
        
        # Set ticks and labels
        ax.set_xticks(np.arange(len(action_names)))
        ax.set_yticks(np.arange(len(performance_names)))
        ax.set_xticklabels(action_names)
        ax.set_yticklabels(performance_names)
        
        plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
        
        # Add text annotations
        for i in range(len(performance_names)):
            for j in range(len(action_names)):
                text = ax.text(j, i, f'{q_values[i, j]:.2f}',
                              ha="center", va="center", 
                              color="black", fontsize=10)
        
        ax.set_ylabel('Performance Level', fontsize=12)
        ax.set_xlabel('Action', fontsize=12)
        ax.set_title('Q-Table Values (Engaged Emotion)', fontsize=14, fontweight='bold')
        
        fig.colorbar(im, ax=ax, label='Q-Value')
        fig.tight_layout()
        
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Q-table heatmap saved to {output_path}")
        plt.close()


def create_evaluation_report(classifier, rl_agent, X_test, y_test, 
                            output_dir='visualizations'):
    """
    Create complete evaluation report with all visualizations.
    
    Args:
        classifier: trained EmotionClassifier
        rl_agent: trained QLearningAgent
        X_test: test features
        y_test: test labels
        output_dir: directory to save visualizations
    """
    print("\n" + "="*60)
    print("EVALUATION REPORT")
    print("="*60)
    
    # ML Evaluation
    print("\n[1] EMOTION CLASSIFICATION METRICS")
    print("-" * 60)
    
    evaluator = MLEvaluator()
    y_pred = []
    
    # Get predictions
    for i, sample_features in enumerate(X_test):
        sample_dict = {
            'accuracy': sample_features[0],
            'avg_time_per_question': sample_features[1],
            'skip_count': int(sample_features[2]),
            'hint_count': int(sample_features[3]),
            'attempt_count': int(sample_features[4])
        }
        emotion_name = classifier.predict(sample_dict)
        # Convert back to label
        from src.emotion_classifier import EMOTION_TO_ID
        y_pred.append(EMOTION_TO_ID[emotion_name])
    
    evaluator.add_batch(y_test, y_pred)
    metrics = evaluator.compute_metrics()
    
    print(f"Overall Accuracy: {metrics['accuracy']:.4f}")
    print(f"\nPer-Class Metrics:")
    emotion_names = ['Engaged', 'Confused', 'Frustrated', 'Bored']
    for i, emotion in enumerate(emotion_names):
        print(f"  {emotion}:")
        print(f"    Precision: {metrics['per_class_metrics']['precision'][i]:.4f}")
        print(f"    Recall: {metrics['per_class_metrics']['recall'][i]:.4f}")
        print(f"    F1: {metrics['per_class_metrics']['f1'][i]:.4f}")
    
    # Create visualizations
    print("\nGenerating visualizations...")
    evaluator.visualize_confusion_matrix(f'{output_dir}/confusion_matrix.png')
    evaluator.visualize_metrics_summary(f'{output_dir}/metrics_summary.png')
    
    # Feature importance
    print("\n[2] FEATURE IMPORTANCE")
    print("-" * 60)
    feature_importance = classifier.get_feature_importance()
    for feature, importance in sorted(feature_importance.items(), 
                                     key=lambda x: x[1], reverse=True):
        print(f"  {feature}: {importance:.4f}")
    
    # RL Evaluation
    print("\n[3] REINFORCEMENT LEARNING METRICS")
    print("-" * 60)
    print(f"Episodes Completed: {rl_agent.episode_count}")
    print(f"Q-Value Updates: {rl_agent.update_count}")
    print(f"Unique States Explored: {len(rl_agent.q_table)}")
    print(f"Current Exploration Rate (epsilon): {rl_agent.epsilon:.4f}")
    
    if rl_agent.episode_rewards:
        print(f"Average Episode Reward: {np.mean(rl_agent.episode_rewards):.4f}")
        print(f"Max Episode Reward: {np.max(rl_agent.episode_rewards):.4f}")
        print(f"Min Episode Reward: {np.min(rl_agent.episode_rewards):.4f}")
        
        # Create visualizations
        RLEvaluator.visualize_training_progress(
            rl_agent.episode_rewards,
            f'{output_dir}/rl_training_progress.png'
        )
    
    # Q-table sample
    print("\n[4] Q-TABLE SAMPLE")
    print("-" * 60)
    q_summary = rl_agent.get_q_table_summary()
    for state, actions in list(q_summary.items())[:3]:
        print(f"State: {state}")
        for action, q_val in actions.items():
            print(f"  {action}: {q_val:.4f}")
    
    if q_summary:
        RLEvaluator.visualize_q_table_heatmap(q_summary, f'{output_dir}/q_table_heatmap.png')
    
    print("\n" + "="*60)
    print("Evaluation complete! Check visualizations/ directory.")
    print("="*60 + "\n")
    
    return {
        'ml_metrics': metrics,
        'feature_importance': feature_importance,
        'rl_stats': {
            'episodes': rl_agent.episode_count,
            'updates': rl_agent.update_count,
            'states': len(rl_agent.q_table),
            'epsilon': rl_agent.epsilon,
            'avg_reward': np.mean(rl_agent.episode_rewards) if rl_agent.episode_rewards else 0
        }
    }
