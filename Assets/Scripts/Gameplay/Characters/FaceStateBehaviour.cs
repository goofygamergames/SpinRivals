using UnityEngine;

namespace SpinRivals.Characters
{
    /// <summary>
    /// Put on an Animator state to show a face while the state plays (a Fury face on an attack, Crying on a loss).
    /// The FaceController sits on the same GameObject as the Animator.
    /// For face states entered by a trigger, turn on Can Transition To Self on the transition,
    /// or firing the same trigger twice does not restart the face.
    /// </summary>
    public class FaceStateBehaviour : StateMachineBehaviour
    {
        public FaceExpression expression = FaceExpression.Idle;
        [Tooltip("Go back to the default face when the state ends.")]
        public bool resetOnExit = true;

        public override void OnStateEnter(Animator animator, AnimatorStateInfo stateInfo, int layerIndex)
        {
            if (animator.TryGetComponent(out FaceController face)) face.SetExpression(expression);
        }

        public override void OnStateExit(Animator animator, AnimatorStateInfo stateInfo, int layerIndex)
        {
            if (resetOnExit && animator.TryGetComponent(out FaceController face) && face.Current == expression)
                face.ResetToDefault();
        }
    }
}
