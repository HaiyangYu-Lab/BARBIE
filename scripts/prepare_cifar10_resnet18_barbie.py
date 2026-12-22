from pathlib import Path
import argparse
import os


def link_files(src_dir, dst_dir, limit, prefix):
    dst_dir.mkdir(parents=True, exist_ok=True)
    paths = sorted(Path(src_dir).glob('*.pth'))[:limit]
    for idx, src in enumerate(paths):
        dst = dst_dir / f'{prefix}_{idx}.pth'
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        os.symlink(src, dst)
    return len(paths)


def discover_poison_types(source_root):
    poison_root = source_root / 'poison_model'
    prefix = 'image-cifar10-'
    suffix = '-resnet18'
    poison_types = []
    for path in sorted(poison_root.glob(f'{prefix}*{suffix}')):
        if path.is_dir():
            poison_types.append(path.name[len(prefix):-len(suffix)])
    return poison_types


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--source_root', required=True,
                        help='Directory containing clean_model/ and poison_model/')
    parser.add_argument('--output_root', default='saved_models/cifar10_resnet18_models')
    parser.add_argument('--benign_limit', type=int, default=3)
    parser.add_argument('--poison_limit', type=int, default=2)
    parser.add_argument('--poison_types', nargs='+', default=['all'],
                        help='Attack names to link, or "all" to discover every CIFAR10 ResNet18 attack directory.')
    args = parser.parse_args()

    source_root = Path(args.source_root).expanduser().resolve()
    output_root = Path(args.output_root)
    output_root.mkdir(parents=True, exist_ok=True)

    poison_types = discover_poison_types(source_root) if args.poison_types == ['all'] else args.poison_types
    if not poison_types:
        raise RuntimeError(f'No CIFAR10 ResNet18 poison directories found under {source_root / "poison_model"}')

    clean_dir = source_root / 'clean_model' / 'cifar10' / 'resnet18'
    count = link_files(clean_dir, output_root / 'benign', args.benign_limit, 'benign')
    print(f'linked benign: {count} from {clean_dir}')

    for poison_type in poison_types:
        poison_dir = source_root / 'poison_model' / f'image-cifar10-{poison_type}-resnet18'
        count = link_files(poison_dir, output_root / f'poisoned_{poison_type}', args.poison_limit, f'poisoned_{poison_type}')
        print(f'linked {poison_type}: {count} from {poison_dir}')

    print('poison types:', ', '.join(poison_types))
    print(f'output root: {output_root.resolve()}')


if __name__ == '__main__':
    main()
