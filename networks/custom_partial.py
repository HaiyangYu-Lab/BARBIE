import torch


class CustomPartialModel(torch.nn.Module):
    def __init__(self, partial_model, feature_shape):
        super(CustomPartialModel, self).__init__()
        self.partial_model = partial_model
        self.input_shapes = [torch.Size(feature_shape)]

    def forward(self, x):
        return self.partial_model(x)


def load_custom_partial_model(saved_model_path, feature_shape):
    ckpt = torch.load(saved_model_path, map_location='cpu')
    if isinstance(ckpt, torch.nn.Module):
        partial_model = ckpt
    elif isinstance(ckpt, dict):
        partial_model = ckpt.get('partial_model') or ckpt.get('model')
        if not isinstance(partial_model, torch.nn.Module):
            raise ValueError(
                'Custom partial checkpoints must save a torch.nn.Module under '
                'the key "partial_model" or "model", or save the module directly.'
            )
    else:
        raise ValueError('Unsupported custom partial checkpoint format.')
    return CustomPartialModel(partial_model, feature_shape)
