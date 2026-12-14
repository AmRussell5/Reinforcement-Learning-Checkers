""" trains the TD(lambda) checkers evaluation by self-play and saves the
    learned weights, e.g.:
        python train_rl.py                    # 1000 episodes, rl_weights.pt
        python train_rl.py --episodes 200     # a shorter training run
    then play against it with: python main.py rl """

import argparse

from rl_agent import DEFAULT_WEIGHTS_PATH, TDLearner


def main():
    parser = argparse.ArgumentParser(
        description="Train the checkers value network by TD(lambda) self-play.")
    parser.add_argument("--episodes", type=int, default=1000,
                        help="number of self-play games to train on (default: 1000)")
    parser.add_argument("--lr", type=float, default=1e-3,
                        help="Adam learning rate (default: 0.001)")
    parser.add_argument("--lambda", dest="td_lambda", type=float, default=0.8,
                        metavar="LAMBDA",
                        help="TD lambda for the returns (default: 0.8)")
    parser.add_argument("--epsilon-start", type=float, default=0.3,
                        help="exploration probability at the start (default: 0.3)")
    parser.add_argument("--epsilon-end", type=float, default=0.05,
                        help="exploration probability at the end (default: 0.05)")
    parser.add_argument("--log-every", type=int, default=100,
                        help="print progress every this many episodes (default: 100)")
    parser.add_argument("--seed", type=int, default=0,
                        help="random seed (default: 0)")
    parser.add_argument("--save", default=DEFAULT_WEIGHTS_PATH,
                        help=f"where to save the trained weights (default: {DEFAULT_WEIGHTS_PATH})")
    args = parser.parse_args()

    learner = TDLearner(lr=args.lr, td_lambda=args.td_lambda,
                        epsilon_start=args.epsilon_start,
                        epsilon_end=args.epsilon_end, seed=args.seed)
    learner.train(args.episodes, log_every=args.log_every)
    learner.save(args.save)
    print(f"Saved trained weights to {args.save}")


if __name__ == "__main__":
    main()
