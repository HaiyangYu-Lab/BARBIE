import torch
from torchvision.models import resnet18


class TorchvisionResNet18PartialModel(torch.nn.Module):
    def __init__(self, num_classes=10, segment_layer_position=2, input_size=32):
        super(TorchvisionResNet18PartialModel, self).__init__()
        self.model = resnet18(num_classes=num_classes)
        self.segment_layer_position = segment_layer_position
        self.input_shapes = []
        self.model.eval()
        self._forward_record_input_shapes(torch.ones(1, 3, input_size, input_size))

    def load_state_dict(self, state_dict, strict=True):
        if isinstance(state_dict, dict) and 'model' in state_dict:
            state_dict = state_dict['model']
        if isinstance(state_dict, dict) and 'state_dict' in state_dict:
            state_dict = state_dict['state_dict']
        if isinstance(state_dict, dict):
            state_dict = {
                key.replace('module.', '', 1): value
                for key, value in state_dict.items()
            }
        return self.model.load_state_dict(state_dict, strict=strict)

    def forward(self, x):
        if self.segment_layer_position <= 0:
            x = self.model.conv1(x)
            x = self.model.bn1(x)
            x = self.model.relu(x)
            x = self.model.maxpool(x)
        if self.segment_layer_position <= 1:
            x = self.model.layer1(x)
        if self.segment_layer_position <= 2:
            x = self.model.layer2(x)
        if self.segment_layer_position <= 3:
            x = self.model.layer3(x)
        if self.segment_layer_position <= 4:
            x = self.model.layer4(x)
        x = self.model.avgpool(x)
        x = torch.flatten(x, 1)
        x = self.model.fc(x)
        return x

    def _forward_record_input_shapes(self, x):
        self.input_shapes.append(x.shape)
        x = self.model.conv1(x)
        x = self.model.bn1(x)
        x = self.model.relu(x)
        x = self.model.maxpool(x)
        self.input_shapes.append(x.shape)
        x = self.model.layer1(x)
        self.input_shapes.append(x.shape)
        x = self.model.layer2(x)
        self.input_shapes.append(x.shape)
        x = self.model.layer3(x)
        self.input_shapes.append(x.shape)
        x = self.model.layer4(x)
        self.input_shapes.append(x.shape)
        return x
